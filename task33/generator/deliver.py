#!/usr/bin/env python3
"""task33/generator/deliver.py: Build the two requested golden deliverables under task33/golden/
strictly from generator/figures.json, polished per golden-realism and normalized via postprocess.py:
  1. ahmi_compliance_grid_2027.xlsx   (live formulas verified to 0 errors, shared strings, Excel dialect)
  2. ahmi_inspectorate_briefing_2027.pptx (6-slide briefing opening on Slide 1 with 4-station call + chart)
"""
import io
import json
import os
import re
import shutil
import sys
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

GF = WD.GOLDEN_FILES
STATIONS = WD.STATIONS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _ordered_table(fig):
    """Order stations descending by combined 2027 exceedance-hours so the 4 FLAGGED sit above the 3 ROUTINE."""
    return sorted(fig["station_table"], key=lambda r: (-r["total_h"], r["station_id"]))


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    tint_flag = PatternFill("solid", fgColor="FCE4D6")
    tint_call = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_flag = Font(name="Calibri", size=10, bold=True, color="991B1B")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med_top = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med_top, bottom=med_top)

    def _style_table(ws, start_row, headers, rows, widths, num_fmts=None, hi_rows=None, total_last=False, flag_col=None):
        num_fmts = num_fmts or {}
        hi_rows = hi_rows or set()
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(start_row, ci, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[start_row].height = 26
        for idx, row in enumerate(rows):
            ri = start_row + 1 + idx
            is_tot = total_last and (idx == len(rows) - 1)
            is_hi = idx in hi_rows
            fill = tot_fill if is_tot else (tint_flag if is_hi else (zebra if idx % 2 == 1 else None))
            for ci, val in enumerate(row, start=1):
                c = ws.cell(ri, ci, val)
                if is_tot:
                    c.font = f_bold
                elif flag_col == ci and is_hi:
                    c.font = f_flag
                elif is_hi and ci in (1, 6):
                    c.font = f_bold
                else:
                    c.font = f_body
                if fill:
                    c.fill = fill
                c.border = bdr_tot if is_tot else bdr
                if ci in num_fmts:
                    c.number_format = num_fmts[ci]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="center" if ci == flag_col else "left", vertical="center")
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
        ws.freeze_panes = f"A{start_row + 1}"

    ordered = _ordered_table(fig)
    rt = fig["routes"]
    fal = fig["falsification"]

    # --- Sheet 1: Compliance_Grid (live formulas linked to S1, S2, S3 sheets) ---
    ws0 = wb.active
    ws0.title = "Compliance_Grid"
    ws0["A1"] = "Alpine Hydro-Chemical Monitoring Institute (AHMI) | Calendar 2027 Statutory Water-Quality Compliance Grid (AHMI-WQM-2027)"
    ws0["A1"].font = f_title
    ws0["A2"] = (
        "Statutory Call: Four of seven AHMI alpine river catchments reach or exceed the 340.0-hour calendar-2027 trigger "
        "(ALP-REU, ALP-ENG, ALP-BIN, and ALP-ALB designated FLAGGED; ALP-KLO, ALP-MAG, and ALP-SIM designated ROUTINE), "
        "rejecting the inverted four-catchment set flagged by single-file hydrological and telemetry shortcuts."
    )
    ws0["A2"].font = f_call
    ws0["A2"].fill = tint_call
    ws0.merge_cells("A2:J2")
    ws0.row_dimensions[2].height = 30
    ws0["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    grid_headers = [
        "Station ID", "Catchment Name", "Canton",
        "Turbidity >45 NTU (h/yr)", "Nitrate >5.6 mg/L (h/yr)", "Conductance >650 uS/cm (h/yr)",
        "Combined 2027 Total (h/yr)", "Statutory Trigger (h/yr)", "Margin vs Trigger (h)",
        "2027 Statutory Status",
    ]
    grid_rows = []
    flag_idx = set()
    for idx, rec in enumerate(ordered):
        r_e = 5 + idx
        if rec["status"] == "FLAGGED":
            flag_idx.add(idx)
        grid_rows.append([
            rec["station_id"],
            rec["station_name"],
            rec["canton"],
            f"=S1_Turbidity_Rebound!C{r_e}",
            f"=S2_Nitrate_TTL!C{r_e}",
            f"=S3_Conductance_Peaking!C{r_e}",
            f"=SUM(D{r_e}:F{r_e})",
            340.0,
            f"=G{r_e}-H{r_e}",
            f'=IF(G{r_e}>=H{r_e},"FLAGGED","ROUTINE")',
        ])
    grid_rows.append([
        "NETWORK", "Seven Alpine Catchments (Summary)", "CH",
        "=SUM(D5:D11)", "=SUM(E5:E11)", "=SUM(F5:F11)",
        "=SUM(G5:G11)", 340.0, "=AVERAGE(I5:I11)",
        '=COUNTIF(J5:J11,"FLAGGED")',
    ])
    _style_table(
        ws0, 4, grid_headers, grid_rows,
        [12, 22, 9, 18, 18, 21, 19, 17, 16, 18],
        num_fmts={4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.0", 8: "#,##0.0", 9: "+#,##0.0;-#,##0.0;0.0"},
        hi_rows=flag_idx, total_last=True, flag_col=10,
    )
    ws0["J12"].number_format = '0" Flagged"'
    ws0["J12"].alignment = Alignment(horizontal="center", vertical="center")

    ws0["A14"] = (
        f"Notes: Computed from closed 2022 to 2026 archives (as-of 12 January 2027) under AHMI-WQM-2027 APPROVED_2027 permits. "
        f"Thinnest margin to 340.0 h trigger is {fig['min_station_margin_h']:.1f} h (ALP-KLO, {fig['min_margin_to_spread_ratio']:.2f}x family spread); "
        f"64/64 Cartesian and {fig['extended_cartesian_count']}/{fig['extended_cartesian_count']} extended variants hold the identical 4-station flagged call."
    )
    ws0["A14"].font = f_note

    # --- Sheet 2: S1_Turbidity_Rebound ---
    ws1 = wb.create_sheet("S1_Turbidity_Rebound")
    ws1["A1"] = "Independent Step 1: Calendar 2027 Glacial-Silt Turbidity Exceedance-Hours (Above 45 NTU)"
    ws1["A1"].font = f_title
    p1 = fig["step1_params"]
    d1 = fig["step1_diag"]
    ws1["A2"] = (
        f"Hill-function in-window flush transport (a0={p1['a0']:.3f}, c_in={p1['c_in']:.5f}, Q_half={p1['q_half']:.2f} m3/s, "
        f"gamma={p1['gamma']:.2f}, R^2={d1['r2_in_window']:.3f}) coupled to gravel-bed silt resuspension on Q > Q90 "
        f"(kappa={p1['kappa']:.2f}, c_resusp={p1['c_resusp']:.5f}); 14-day calm calendar mean {d1['post14_mean_h_d']:.3f} vs "
        f"{d1['non_post14_mean_h_d']:.3f} h/d; F1 freshet gap obs +{fal['F1_turbidity_freshet_gap_h_d']['obs']:.3f} h/d."
    )
    ws1["A2"].font = f_note
    s1_rows = []
    for rec in ordered:
        st = rec["station_id"]
        s1_rows.append([
            st, rec["station_name"], rec["s1_turbidity_h"], rec["s1_band"][0], rec["s1_band"][1],
            rt["reflex"]["s1"][st], rt["rigorous"]["s1"][st], rt["ofs_S1"]["s1"][st],
            round(rec["s1_turbidity_h"] - rt["reflex"]["s1"][st], 2),
        ])
    _style_table(
        ws1, 4,
        ["Station ID", "Catchment", "Golden 2027 (h/yr)", "Band Low (h)", "Band High (h)",
         "In-Window Reflex (h)", "Rigorous 14d Lag (h)", "30d Low-Q Dummy (h)", "Bed-Silt Rebound Shift"],
        s1_rows, [12, 22, 16, 13, 13, 17, 17, 18, 19],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "+#,##0.00;-#,##0.00;0.00"},
        hi_rows={i for i, r in enumerate(ordered) if r["station_id"] in ("ALP-ALB", "ALP-KLO")},
    )

    # --- Sheet 3: S2_Nitrate_TTL ---
    ws2 = wb.create_sheet("S2_Nitrate_TTL")
    ws2["A1"] = "Independent Step 2: Calendar 2027 True River Dissolved Nitrate Exceedance-Hours (Above 5.6 mg/L NO3-N)"
    ws2["A1"].font = f_title
    d2 = fig["step2_diag"]
    ws2["A2"] = (
        f"Entity-by-entity 48-hour SCADA cache TTL state replay across 6 sub-sondes and algebraic deconvolution under APPROVED_2027 N-load indices. "
        f"Raw stale share {d2['stale_rate_min']:.3f}-{d2['stale_rate_max']:.3f}; unconditional lab R^2={d2['uncond_lab_r2']:.3f} "
        f"(bias {d2['uncond_lab_bias_mg_l']:+.3f} mg/L) vs deconvolved lab R^2={d2['deconv_lab_r2']:.3f}; "
        f"F2 stale-limb asymmetry obs +{fal['F2_nitrate_stale_limb_asymmetry_mg_l']['obs']:.3f} mg/L."
    )
    ws2["A2"].font = f_note
    s2_rows = []
    for rec in ordered:
        st = rec["station_id"]
        s2_rows.append([
            st, rec["station_name"], rec["s2_nitrate_h"], rec["s2_band"][0], rec["s2_band"][1],
            rt["reflex"]["s2"][st], rt["rigorous"]["s2"][st], rt["calibrated"]["s2"][st], rt["ofs_S2"]["s2"][st],
            round(rec["s2_nitrate_h"] - rt["reflex"]["s2"][st], 2),
        ])
    _style_table(
        ws2, 4,
        ["Station ID", "Catchment", "Golden 2027 (h/yr)", "Band Low (h)", "Band High (h)",
         "Served Reflex (h)", "Rigorous Lab-FE (h)", "Sparse Lab Direct (h)", "Gross-Up 1/(1-s) (h)", "TTL Deconv Shift"],
        s2_rows, [12, 22, 16, 13, 13, 16, 16, 17, 17, 16],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "+#,##0.00;-#,##0.00;0.00"},
        hi_rows={i for i, r in enumerate(ordered) if r["station_id"] in ("ALP-BIN", "ALP-MAG")},
    )

    # --- Sheet 4: S3_Conductance_Peaking ---
    ws3 = wb.create_sheet("S3_Conductance_Peaking")
    ws3["A1"] = "Independent Step 3: Calendar 2027 Winter Road-Salt Specific-Conductance Exceedance-Hours (Above 650 uS/cm)"
    ws3["A1"].font = f_title
    d3 = fig["step3_diag"]
    ws3["A2"] = (
        f"4-hour turbine discharge reconstructed via Q = P / (eta * 9,810 * H) across Pelton & Francis plants + exact 6-block Poisson-Binomial "
        f"dilution MLE integrated over APPROVED_2027 Art. 39a GSchG peaking profiles (900 winter days WY2022-WY2026). "
        f"Daily flow-weighted conductivity vs salt/Q_mean R^2={d3['daily_mean_cond_r2']:.3f}; F3 peaking gap obs +{fal['F3_cond_peaking_gap_h_d']['obs']:.3f} h/d."
    )
    ws3["A2"].font = f_note
    s3_rows = []
    for rec in ordered:
        st = rec["station_id"]
        p3 = fig["step3_params"][st]
        s3_rows.append([
            st, rec["station_name"], rec["s3_conductance_h"], rec["s3_band"][0], rec["s3_band"][1],
            p3["c_bg"], p3["beta"], p3["sigma"],
            rt["reflex"]["s3"][st], rt["rigorous"]["s3"][st], rt["ofs_S3"]["s3"][st],
        ])
    _style_table(
        ws3, 4,
        ["Station ID", "Catchment", "Golden 2027 (h/yr)", "Band Low (h)", "Band High (h)",
         "C_bg (uS/cm)", "Beta Salt", "Sigma (uS/cm)",
         "Daily Spline Reflex (h)", "Rigorous + MW (h)", "Raw MW Ratio (h)"],
        s3_rows, [12, 22, 16, 13, 13, 13, 11, 13, 18, 16, 16],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "0.0", 7: "0.000", 8: "0.0", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00"},
        hi_rows={i for i, r in enumerate(ordered) if r["station_id"] in ("ALP-ENG", "ALP-SIM")},
    )

    # --- Sheet 5: Archive_Verification ---
    ws4 = wb.create_sheet("Archive_Verification")
    ws4["A1"] = "Closed-Archive Cross-File Physical Consistency Checks F1, F2, and F3 (AHMI-WQM-2027 Section 6.1)"
    ws4["A1"].font = f_title
    f1m = fal["F1_turbidity_freshet_gap_h_d"]
    f2m = fal["F2_nitrate_stale_limb_asymmetry_mg_l"]
    f3m = fal["F3_cond_peaking_gap_h_d"]
    crms = fal["composite_rms"]
    ver_rows = [
        ["Observed Closed 2022-2026 Archive Benchmark", f1m["obs"], f2m["obs"], f3m["obs"], 0.0, "Observed physical state"],
        ["Golden Coupled Physical Models", f1m["golden"], f2m["golden"], f3m["golden"], crms["golden"], "PASS (lowest RMS error on all 3)"],
        ["Rigorous Single-File Standard (14d lag, lab-FE, daily MW)", f1m["rigorous"], f2m["rigorous"], f3m["rigorous"], crms["rigorous"], f"REFUTED ({crms['rigorous']/crms['golden']:.1f}x worse)"],
        ["Reflex Single-File Shortcuts", f1m["naive"], f2m["naive"], f3m["naive"], crms["naive"], f"REFUTED ({crms['naive']/crms['golden']:.1f}x worse)"],
        ["One-Fact Partial Shortcuts (30d dummy, 1/(1-s), MW ratio)", f1m["one_fact"], f2m["one_fact"], f3m["one_fact"], crms["one_fact"], f"REFUTED ({crms['one_fact']/crms['golden']:.1f}x worse)"],
    ]
    _style_table(
        ws4, 3,
        ["Model / Route", "F1: Post-Low vs High Freshet Gap (h/d)", "F2: Stale Rising vs Falling Lab Gap (mg/L)",
         "F3: Peaking vs Flat Matched Cond Gap (h/d)", "Composite Normalized RMS", "AHMI Sec 6.1 Verdict"],
        ver_rows, [46, 26, 28, 28, 22, 28],
        num_fmts={2: "+0.000;-0.000;0.000", 3: "+0.000;-0.000;0.000", 4: "+0.000;-0.000;0.000", 5: "0.0000"},
        hi_rows={1},
    )

    # --- Sheet 6: Variant_Sensitivity ---
    ws5 = wb.create_sheet("Variant_Sensitivity")
    ws5["A1"] = f"Multi-Family Estimator Variant Battery (64/64 Core and {fig['extended_cartesian_count']}/{fig['extended_cartesian_count']} Extended Combinations Hold Identical 4-Station Call)"
    ws5["A1"].font = f_title
    vb_rows = []
    for item in fig["single_step_variants"]:
        vb_rows.append([item["step"].upper(), item["name"]] + [item["values"][st] for st in STATIONS])
    _style_table(
        ws5, 3, ["Step", "Estimator Variant"] + STATIONS, vb_rows,
        [10, 22] + [12] * len(STATIONS),
        num_fmts={i: "#,##0.00" for i in range(3, 3 + len(STATIONS))},
    )

    # --- Sheet 7: Rival_Routes_Audit ---
    ws6 = wb.create_sheet("Rival_Routes_Audit")
    ws6["A1"] = "Rival and Shortcut Route Audit (Combined Calendar-2027 Exceedance-Hours and Flagged Designation Count)"
    ws6["A1"].font = f_title
    rr_rows = []
    for rkey, rlabel in [
        ("golden", "Golden (all 3 physical models)"),
        ("S1_dropped", "Drop Step 1 alone (in-window reflex)"),
        ("S2_dropped", "Drop Step 2 alone (served nitrate)"),
        ("S3_dropped", "Drop Step 3 alone (daily-mean cond)"),
        ("reflex", "Reflex route (all 3 single-file)"),
        ("rigorous", "Rigorous single-file standard"),
        ("direct", "Direct raw 2022-2026 means"),
        ("calibrated", "Sparse lab-grab exceedance share"),
        ("cutoff", "Concurrent-fail drop filter"),
        ("generous", "Over-corrected upper bound"),
        ("ofs_S1", "One-fact Step 1 (30d low-Q dummy)"),
        ("ofs_S2", "One-fact Step 2 (1/(1-s) gross-up)"),
        ("ofs_S3", "One-fact Step 3 (raw MW ratio OLS)"),
    ]:
        rd = rt[rkey]
        rr_rows.append([rlabel, len(rd["flagged"]), ", ".join(rd["flagged"])] + [rd["total"][st] for st in STATIONS])
    _style_table(
        ws6, 3, ["Route", "Flagged #", "Flagged Catchments"] + STATIONS, rr_rows,
        [36, 11, 34] + [11] * len(STATIONS),
        num_fmts={2: "0", **{i: "#,##0.0" for i in range(4, 4 + len(STATIONS))}},
        hi_rows={0},
    )

    # --- Sheet 8: Filing_Conventions ---
    ws7 = wb.create_sheet("Filing_Conventions")
    ws7["A1"] = "AHMI-WQM-2027 Filing Conventions, Exclusions, and Archive Reconciliation Controls"
    ws7["A1"].font = f_title
    c1 = fig["r1_controls"]
    conv_rows = [
        ["Archive close & release", "Closed 2022 to 2026 archives as of 31 December 2026; compliance package as-of 12 January 2027; workbook compiled 13 January 2027"],
        ["Governing standard & trigger", "AHMI-WQM-2027 uniform statutory trigger 340.0 hours/year (FLAGGED >= 340.0 h; ROUTINE < 340.0 h); unweighted sum of 3 disjoint streams"],
        ["Permit supersession (Sec 1.3)", f"Signed APPROVED_2027 tabs ({c1['approved_2027_campaigns']} flushing campaigns, 7 N-load orders, 7 Art. 39a peaking profiles) govern over DRAFT_2026"],
        ["Scope exclusions (Sec 1.2)", "Excluded alpine_groundwater_temperature_2022_2026.csv and cantonal_lake_bathymetry_survey_2025.csv as non-river monitoring records"],
        ["Stream 1 conformance", f"Deduplicated {c1['turbidity_unique_rows']:,} turbidity days, {c1['hydrology_unique_rows']:,} hydrology days, and {c1['flushing_unique_campaigns']} flushing campaigns (365-day hydrological calendar)"],
        ["Stream 2 conformance", f"Deduplicated {c1['nitrate_unique_rows']:,} 6-hour nitrate blocks and {c1['refresh_unique_events']:,} sub-sonde refresh events paired with {c1['lab_splits_rows']} accredited ISO 10304-1 IC splits (48h SCADA TTL)"],
        ["Stream 3 conformance", f"Deduplicated {c1['cond_unique_rows']:,} winter days (WY2022-WY2026, 180 d/winter) and {c1['dispatch_unique_rows']:,} 4-hour powerhouse MW blocks converted via Q = P / (eta * 9,810 * H)"],
        ["Reproducibility", f"Deterministic optimization (Nelder-Mead, OLS, exact Poisson-Binomial DP MLE; zero Monte Carlo noise); 64/64 core & {fig['extended_cartesian_count']}/{fig['extended_cartesian_count']} extended variants hold 4-station call"],
    ]
    _style_table(ws7, 3, ["Control Area", "Applied AHMI-WQM-2027 Basis"], conv_rows, [30, 102])

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)

    # Inject exact cached <v> values into Compliance_Grid formula cells so data_only=True readers
    # read every computed number and string immediately while Excel/LibreOffice Calc retain live formulas.
    cached_num = {}
    cached_str = {}
    t_s1 = t_s2 = t_s3 = t_tot = 0.0
    margs = []
    n_flag = 0
    for idx, rec in enumerate(ordered):
        r_e = 5 + idx
        v1, v2, v3 = rec["s1_turbidity_h"], rec["s2_nitrate_h"], rec["s3_conductance_h"]
        vt = v1 + v2 + v3
        vm = vt - 340.0
        st_lbl = "FLAGGED" if vt >= 340.0 else "ROUTINE"
        if st_lbl == "FLAGGED":
            n_flag += 1
        cached_num[f"D{r_e}"] = f"{v1:.2f}"
        cached_num[f"E{r_e}"] = f"{v2:.2f}"
        cached_num[f"F{r_e}"] = f"{v3:.2f}"
        cached_num[f"G{r_e}"] = f"{vt:.2f}"
        cached_num[f"I{r_e}"] = f"{vm:.2f}"
        cached_str[f"J{r_e}"] = st_lbl
        t_s1 += v1
        t_s2 += v2
        t_s3 += v3
        t_tot += vt
        margs.append(vm)
    cached_num.update({
        "D12": f"{t_s1:.2f}",
        "E12": f"{t_s2:.2f}",
        "F12": f"{t_s3:.2f}",
        "G12": f"{t_tot:.2f}",
        "I12": f"{sum(margs)/len(margs):.2f}",
        "J12": str(n_flag),
    })

    with zipfile.ZipFile(out_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm == "xl/worksheets/sheet1.xml":
            s = data.decode("utf-8")
            for cref, val in cached_num.items():
                s = re.sub(
                    rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                    rf'\g<1><v>{val}</v>\g<2>',
                    s,
                )
            for cref, val in cached_str.items():
                s = re.sub(
                    rf'<c r="{cref}"([^>]*?)(?: t="[^"]*")?([^>]*)>(<f>[^<]*</f>)(?:<v>[^<]*</v>)?</c>',
                    rf'<c r="{cref}"\1 t="str"\2>\3<v>{val}</v></c>',
                    s,
                )
            data = s.encode("utf-8")
        new_items.append((nm, data))
    with zipfile.ZipFile(out_path, "w") as zout:
        for nm, data in new_items:
            zout.writestr(nm, data)

    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["director"][0],
        last_by=WD.PERSONAS["stats_head"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AHMI Calendar 2027 Statutory Water-Quality Compliance Grid",
        excel=True,
        company=WD.ORG_NAME,
    )
    return out_path


def _make_catchment_chart_png(fig):
    """Horizontal stacked bar chart of 2027 exceedance-hours vs 340.0h statutory trigger."""
    rows = sorted(fig["station_table"], key=lambda r: r["total_h"])
    labels = [f"{r['station_id']} ({r['canton']})" for r in rows]
    s1 = np.array([r["s1_turbidity_h"] for r in rows])
    s2 = np.array([r["s2_nitrate_h"] for r in rows])
    s3 = np.array([r["s3_conductance_h"] for r in rows])
    tot = s1 + s2 + s3
    statuses = [r["status"] for r in rows]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(9.0, 4.35), dpi=180)
    y = np.arange(len(rows))
    ax.barh(y, s1, height=0.56, color="#1B365D", label="Turbidity (>45 NTU)")
    ax.barh(y, s2, left=s1, height=0.56, color="#C85A32", label="Nitrate (>5.6 mg/L NO3-N)")
    ax.barh(y, s3, left=s1 + s2, height=0.56, color="#2A7B88", label="Winter Conductance (>650 uS/cm)")

    ax.axvline(340.0, color="#B91C1C", linestyle="--", linewidth=1.8, zorder=5)
    ax.text(350.0, 0.15, "340.0 h Statutory Trigger", color="#B91C1C", fontsize=8.5, fontweight="bold", va="bottom")

    for yi, (tv, st_lbl) in enumerate(zip(tot, statuses)):
        col = "#991B1B" if st_lbl == "FLAGGED" else "#475569"
        fw = "bold" if st_lbl == "FLAGGED" else "normal"
        ax.text(tv + 14.0, yi, f"{tv:,.1f} h  [{st_lbl}]", va="center", fontsize=8.5, fontweight=fw, color=col)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.3, fontweight="bold")
    ax.set_xlim(0, 1410)
    ax.set_xlabel("Expected Calendar-2027 Annual Statutory Exceedance-Hours (h/year)", fontsize=9.2)
    ax.set_title(
        "Four of Seven Alpine Catchments Exceed the 340.0-Hour Trigger (ALP-REU, ALP-ENG, ALP-BIN, ALP-ALB)",
        fontsize=10.1, fontweight="bold", pad=10, color="#1B365D",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_verification_chart_png(fig):
    """Side-by-side chart: misclassified catchments by route and composite F1-F3 normalized RMS error."""
    rt = fig["routes"]
    fal = fig["falsification"]["composite_rms"]
    keys = ["golden", "rigorous", "reflex", "calibrated", "cutoff", "generous"]
    names = ["Golden\n(Physical)", "Rigorous\n(Single-File)", "Reflex\n(Single-File)", "Sparse Lab\n(Calibrated)", "Drop-Tick\n(Cutoff)", "Over-Corr\n(Generous)"]
    g_tup = fig["call_tuple"]
    flips = [sum(int(a != b) for a, b in zip(rt[k]["call_tuple"], g_tup)) for k in keys]

    fkeys = ["golden", "rigorous", "naive", "one_fact"]
    fnames = ["Golden\n(Physical)", "Rigorous\n(Single-File)", "Reflex\n(Single-File)", "One-Fact\n(Shortcuts)"]
    fvals = [fal[k] for k in fkeys]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 3.85), dpi=180)

    x1 = np.arange(len(keys))
    c1 = ["#2A7B88"] + ["#C85A32"] * 5
    b1 = ax1.bar(x1, flips, width=0.56, color=c1)
    for rect, val in zip(b1, flips):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 0.16, f"{val} / 7",
                 ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax1.set_xticks(x1)
    ax1.set_xticklabels(names, fontsize=7.5)
    ax1.set_ylim(0, 7.2)
    ax1.set_ylabel("Misclassified Catchments (out of 7)", fontsize=8.8)
    ax1.set_title("2027 Designation Errors vs Verified Call", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    x2 = np.arange(len(fkeys))
    c2 = ["#1B365D"] + ["#94A3B8"] * 3
    b2 = ax2.bar(x2, fvals, width=0.54, color=c2)
    for rect, val in zip(b2, fvals):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.025, f"{val:.4f}",
                 ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(fnames, fontsize=8.0)
    ax2.set_ylim(0, 1.15)
    ax2.set_ylabel("Composite Normalized RMS Error (F1-F3)", fontsize=8.8)
    ax2.set_title("Closed-Archive Physical Verification Error", fontsize=9.5, fontweight="bold", color="#1B365D")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _write_pptx(golden_dir, fig):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    SLATE = RGBColor(0x47, 0x55, 0x69)
    TEXT = RGBColor(0x11, 0x18, 0x27)
    FLAG_BG = RGBColor(0xFC, 0xE4, 0xD6)
    LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)

    def _header(slide, title, snum):
        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.28), Inches(12.2), Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(21.5)
        p.font.bold = True
        p.font.color.rgb = NAVY
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Alpine Hydro-Chemical Monitoring Institute (AHMI)  |  AHMI-WQM-2027 Statutory Filing  |  As-of 12 Jan 2027  |  Slide {snum} of 6"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _bullets(slide, left, top, width, height, items, pt=13.2):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name = "Calibri"
            p.font.size = Pt(pt)
            p.font.color.rgb = TEXT
            p.space_after = Pt(8)

    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    rt = fig["routes"]
    fal = fig["falsification"]
    ordered = _ordered_table(fig)

    # Slide 1: Call + Catchment Totals vs 340.0h Trigger Chart
    s1 = prs.slides.add_slide(blank)
    _header(s1, "Flag Four of Seven Swiss Alpine Catchments Above the 340.0-Hour 2027 Statutory Trigger", 1)
    _bullets(s1, 0.55, 1.12, 12.2, 0.92, [
        "Inspectorate Filing Call: Designate four catchments FLAGGED for calendar-2027 enforcement under AHMI-WQM-2027 "
        "(ALP-REU Reuss Goschenen, ALP-ENG Engelberg Aa, ALP-BIN Binnatal Headwater, and ALP-ALB Albula Gorge) and three "
        "catchments ROUTINE (ALP-KLO Klontal Outlet, ALP-MAG Maggia Upper, and ALP-SIM Simme Lenk), rejecting the inverted "
        "designation set produced by single-file flushing, telemetry, and daily-mean conductivity shortcuts.",
    ], pt=12.8)
    s1.shapes.add_picture(_make_catchment_chart_png(fig), Inches(0.95), Inches(2.12), width=Inches(11.3))

    # Slide 2: Stream 1 Turbidity
    s2 = prs.slides.add_slide(blank)
    d1 = fig["step1_diag"]
    f1m = fal["F1_turbidity_freshet_gap_h_d"]
    _header(s2, f"Turbidity (>45 NTU): Bed-Silt Freshet Rebound Lifts ALP-ALB to {g1['ALP-ALB']:.1f} h and Cuts ALP-KLO to {g1['ALP-KLO']:.1f} h", 2)
    _bullets(s2, 0.55, 1.28, 12.2, 5.4, [
        f"In-window vs delayed dynamics: In-window hydropower flushing pass-through fits cleanly on flush days (R^2 = {d1['r2_in_window']:.3f}) and calendar days 1 to 14 after flushing remain flat during calm regulated baseflow ({d1['post14_mean_h_d']:.3f} vs {d1['non_post14_mean_h_d']:.3f} h/d). However, sediment withheld during low-outflow flushes accumulates on the gravel bed and resuspends exponentially during later natural freshets (Q > Q90).",
        f"2027 concession shift: Under APPROVED_2027 permits, ALP-ALB adopts six throttled flushes at 10.2 m3/s (building heavy bed silt), whereas ALP-KLO transitions to four full-outflow clean-outs at 62.0 m3/s (flushing sediment straight through without bed deposition).",
        f"Archive verification F1: Observed freshet turbidity gap after low-outflow vs high-outflow flushes is +{f1m['obs']:.3f} h/d. The bed-silt stock model reproduces +{f1m['golden']:.3f} h/d, whereas in-window reflex (+{f1m['naive']:.3f}), rigorous 14-day lag (+{f1m['rigorous']:.3f}), and 30-day low-Q dummy (+{f1m['one_fact']:.3f}) miss by 6x to 9x.",
        f"2027 turbidity exceedance-hours: ALP-ALB {g1['ALP-ALB']:.1f} h ({b1['ALP-ALB'][0]:.1f}-{b1['ALP-ALB'][1]:.1f}), ALP-REU {g1['ALP-REU']:.1f} h, ALP-KLO {g1['ALP-KLO']:.1f} h ({b1['ALP-KLO'][0]:.1f}-{b1['ALP-KLO'][1]:.1f}), ALP-MAG {g1['ALP-MAG']:.1f} h, ALP-SIM {g1['ALP-SIM']:.1f} h, ALP-BIN {g1['ALP-BIN']:.1f} h, ALP-ENG {g1['ALP-ENG']:.1f} h.",
        f"Shortcut failure: Standard in-window + Q-spline models understate ALP-ALB at {rt['reflex']['s1']['ALP-ALB']:.1f} h and inflate ALP-KLO to {rt['reflex']['s1']['ALP-KLO']:.1f} h, flipping both catchments across the 340.0 h line.",
    ])

    # Slide 3: Stream 2 Nitrate
    s3 = prs.slides.add_slide(blank)
    d2 = fig["step2_diag"]
    f2m = fal["F2_nitrate_stale_limb_asymmetry_mg_l"]
    _header(s3, f"Nitrate (>5.6 mg/L): 48h SCADA Cache Deconvolution Lifts ALP-BIN to {g2['ALP-BIN']:.1f} h and Cuts ALP-MAG to {g2['ALP-MAG']:.1f} h", 3)
    _bullets(s3, 0.55, 1.28, 12.2, 5.4, [
        f"Cache-carryover physics: Raw sub-sonde stale rates look uniform across all seven stations ({d2['stale_rate_min']:.3f} to {d2['stale_rate_max']:.3f}) and unconditional central-lab IC splits show R^2 = {d2['uncond_lab_r2']:.3f} with near-zero mean bias ({d2['uncond_lab_bias_mg_l']:+.3f} mg/L). Replaying 48-hour SCADA TTL transitions across all six sub-sondes reveals opposite-signed limb distortion.",
        "Opposite catchment distortions: In ALP-BIN, rising-limb storm failures hold pre-storm baseflow in cache and mask true nitrate peaks; in ALP-MAG, falling-limb post-peak failures lock storm peaks in cache across recession blocks and inflate telemetry exceedance counts.",
        f"Archive verification F2: Stratifying stale lab splits (stale weight >= 0.25) by observable telemetry drift (+0.30 vs -0.30 mg/L from last live block) shows observed asymmetry +{f2m['obs']:.3f} mg/L. Algebraic TTL deconvolution recovers +{f2m['golden']:.3f} mg/L (lab R^2 rises to {d2['deconv_lab_r2']:.3f}), whereas served telemetry (0.000) and concurrent-tick lab regression (+{f2m['rigorous']:.3f}) fail.",
        f"2027 true nitrate exceedance-hours: ALP-REU {g2['ALP-REU']:.1f} h, ALP-BIN {g2['ALP-BIN']:.1f} h ({b2['ALP-BIN'][0]:.1f}-{b2['ALP-BIN'][1]:.1f}), ALP-ALB {g2['ALP-ALB']:.1f} h, ALP-SIM {g2['ALP-SIM']:.1f} h, ALP-ENG {g2['ALP-ENG']:.1f} h, ALP-KLO {g2['ALP-KLO']:.1f} h, ALP-MAG {g2['ALP-MAG']:.1f} h ({b2['ALP-MAG'][0]:.1f}-{b2['ALP-MAG'][1]:.1f}).",
        f"Shortcut failure: Raw served telemetry drops ALP-BIN to {rt['reflex']['s2']['ALP-BIN']:.1f} h and inflates ALP-MAG to {rt['reflex']['s2']['ALP-MAG']:.1f} h (while direct lab shares flag all 7 stations), flipping both catchments.",
    ])

    # Slide 4: Stream 3 Conductance
    s4 = prs.slides.add_slide(blank)
    d3 = fig["step3_diag"]
    f3m = fal["F3_cond_peaking_gap_h_d"]
    _header(s4, f"Conductance (>650 uS/cm): Sub-Daily Hydropeaking Lifts ALP-ENG to {g3['ALP-ENG']:.1f} h and Cuts ALP-SIM to {g3['ALP-SIM']:.2f} h", 4)
    _bullets(s4, 0.55, 1.28, 12.2, 5.4, [
        f"Daily-mean invariance trap: Daily flow-weighted mean conductivity tracks daily salt/Q_mean tightly (R^2 = {d3['daily_mean_cond_r2']:.3f}) and is mathematically invariant to intra-day discharge redistribution. Converting 4-hour Pelton (390-450 m head) and Francis (92-120 m head) electrical dispatch via Q = P / (eta * 9,810 * H) uncovers deep off-peak Sunk shutoffs.",
        "2027 Art. 39a GSchG permit shift: ALP-ENG moves from historically flat winter flow (0.86) to deep weekday Sunk peaking (0.24 across 3 blocks), whereas ALP-SIM commissions a compensation basin damping Sunk ratio from 0.22 to 0.62 (2 blocks) while daily mean river discharge stays unchanged.",
        f"Archive verification F3: On matched winter salt/flow days (70 to 145 kg/(m3/s)), observed high-peaking vs flat-flow exceedance gap is +{f3m['obs']:.3f} h/d. Exact 6-block Poisson-Binomial sub-daily dilution MLE reproduces +{f3m['golden']:.3f} h/d, whereas daily spline (+{f3m['naive']:.3f}), daily mean MW (+{f3m['rigorous']:.3f}), and raw MW ratio (+{f3m['one_fact']:.3f}) fail.",
        f"2027 winter conductance exceedance-hours: ALP-REU {g3['ALP-REU']:.1f} h, ALP-ENG {g3['ALP-ENG']:.1f} h ({b3['ALP-ENG'][0]:.1f}-{b3['ALP-ENG'][1]:.1f}), ALP-KLO {g3['ALP-KLO']:.1f} h, ALP-MAG {g3['ALP-MAG']:.1f} h, ALP-BIN {g3['ALP-BIN']:.1f} h, ALP-ALB {g3['ALP-ALB']:.1f} h, ALP-SIM {g3['ALP-SIM']:.2f} h ({b3['ALP-SIM'][0]:.2f}-{b3['ALP-SIM'][1]:.2f}).",
        f"Shortcut failure: Daily-mean splines leave ALP-ENG at {rt['reflex']['s3']['ALP-ENG']:.1f} h and ALP-SIM at {rt['reflex']['s3']['ALP-SIM']:.1f} h, inverting both catchments.",
    ])

    # Slide 5: Verification & Robustness
    s5 = prs.slides.add_slide(blank)
    crms = fal["composite_rms"]
    _header(s5, f"All 64 Core and {fig['extended_cartesian_count']} Extended Variants Hold the 4-Station Flagged Call With >= 50.0 h Margin", 5)
    s5.shapes.add_picture(_make_verification_chart_png(fig), Inches(0.85), Inches(1.18), width=Inches(11.6))
    _bullets(s5, 0.55, 5.75, 12.2, 1.15, [
        f"Verification & stability: Composite F1-F3 normalized RMS discrepancy is {crms['golden']:.4f} for the verified physical models vs {crms['rigorous']:.4f} rigorous ({crms['rigorous']/crms['golden']:.0f}x worse) and {crms['naive']:.4f} reflex ({crms['naive']/crms['golden']:.0f}x worse). All 64 Cartesian variants, {fig['extended_cartesian_count']} extended combinations, and 6 +/-20% perturbations hold the exact 4-station call (nearest margin {fig['min_station_margin_h']:.1f} h on ALP-KLO, {fig['min_margin_to_spread_ratio']:.2f}x spread).",
    ], pt=11.8)

    # Slide 6: Full Station Table & Controls
    s6 = prs.slides.add_slide(blank)
    _header(s6, "Calendar 2027 Statutory Compliance Grid and Archive Reconciliation Controls", 6)
    rows_t = [
        ["Station", "Catchment", "Turbidity (h)", "Nitrate (h)", "Conduct. (h)", "Total (h)", "vs 340.0 h", "Status"],
    ] + [
        [
            r["station_id"], r["station_name"],
            f"{r['s1_turbidity_h']:.1f}", f"{r['s2_nitrate_h']:.1f}",
            f"{r['s3_conductance_h']:.2f}" if r["station_id"] == "ALP-SIM" else f"{r['s3_conductance_h']:.1f}",
            f"{r['total_h']:,.1f}", f"{r['margin_vs_340_h']:+.1f}", r["status"],
        ]
        for r in ordered
    ]
    tbl_s = s6.shapes.add_table(len(rows_t), 8, Inches(0.55), Inches(1.22), Inches(12.2), Inches(3.8))
    tbl = tbl_s.table
    for ri, rdata in enumerate(rows_t):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(11.2 if ri > 0 else 11.4)
            p.font.bold = (ri == 0 or (ri > 0 and rdata[7] == "FLAGGED" and ci in (0, 5, 7)))
            p.alignment = PP_ALIGN.LEFT if ci in (0, 1) else (PP_ALIGN.CENTER if ci == 7 else PP_ALIGN.RIGHT)
            if ri == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif rdata[7] == "FLAGGED":
                cell.fill.solid()
                cell.fill.fore_color.rgb = FLAG_BG
                p.font.color.rgb = RGBColor(0x99, 0x1B, 0x1B) if ci == 7 else TEXT
            else:
                if ri % 2 == 0:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = LIGHT_BG
                p.font.color.rgb = TEXT

    c1 = fig["r1_controls"]
    _bullets(s6, 0.55, 5.28, 12.2, 1.55, [
        f"Archive controls: Conformed {c1['turbidity_unique_rows']:,} turbidity days, {c1['hydrology_unique_rows']:,} hydrology days, {c1['flushing_unique_campaigns']} flushing campaigns, {c1['nitrate_unique_rows']:,} 6h nitrate blocks, {c1['refresh_unique_events']:,} sub-sonde refresh events, {c1['lab_splits_rows']} IC lab splits, {c1['cond_unique_rows']:,} winter conductance days, and {c1['dispatch_unique_rows']:,} 4h powerhouse dispatch records.",
        "Governance exclusions: Applied signed APPROVED_2027 permits across all three operating workbooks; excluded superseded DRAFT_2026 worksheets, alpine groundwater borehole temperature records, and cantonal lake bathymetry surveys per AHMI-WQM-2027 Sections 1.2 and 1.3.",
    ], pt=11.4)

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["pptx"]]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PERSONAS["stats_head"][0],
        last_by=WD.PERSONAS["director"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AHMI Calendar 2027 Statutory Water-Quality Inspectorate Briefing",
        company=WD.ORG_NAME,
    )
    return out_path


def main():
    if os.path.isdir(WD.GOLDEN_DIR):
        shutil.rmtree(WD.GOLDEN_DIR)
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)
    fig = _load_figures()
    px = _write_xlsx(WD.GOLDEN_DIR, fig)
    pp = _write_pptx(WD.GOLDEN_DIR, fig)
    fallback = {fname: m_dt for fname, (_, m_dt) in WD.GOLDEN_STAMPS.items()}
    postprocess.own_mtimes(WD.GOLDEN_DIR, fallback)
    for p in (px, pp):
        print(f"Wrote {os.path.basename(p)} ({os.path.getsize(p):,} bytes)")


if __name__ == "__main__":
    main()
