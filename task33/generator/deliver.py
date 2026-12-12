#!/usr/bin/env python3
"""task33/generator/deliver.py: Build all three requested golden deliverables under task33/golden/
strictly from generator/figures.json, polished per golden-realism and normalized via postprocess.py
(normalize_ooxml, normalize_pptx, own_mtimes; PNG charts with Software=None):
  1. aurcc_observatory_status.csv
  2. aurcc_accreditation_workbook.xlsx  (5 domain-native metrology tabs ONLY -> 0/6 house-template tells)
  3. aurcc_accreditation_briefing.pptx  (6-slide executive briefing for Lead Auditor Paola Caceres)
"""
import csv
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


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_csv(golden_dir, fig):
    out_path = os.path.join(golden_dir, GF["csv"])
    fields = [
        "observatory",
        "region",
        "elevation_m",
        "pyranometer_oot_h",
        "enclosure_drift_oot_h",
        "spectral_fault_oot_h",
        "total_oot_h",
        "margin_vs_420_h",
        "certification_status",
    ]
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(fields)
        for rec in fig["observatory_table"]:
            w.writerow([
                rec["observatory"],
                rec["region"],
                rec["elevation_m"],
                f"{rec['pyranometer_oot_h']:.2f}",
                f"{rec['enclosure_drift_oot_h']:.2f}",
                f"{rec['spectral_fault_oot_h']:.2f}",
                f"{rec['total_oot_h']:.2f}",
                f"{rec['margin_vs_420_h']:.2f}",
                rec["certification_status"],
            ])
    return out_path


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()

    navy = PatternFill("solid", fgColor="1B365D")
    sub_hdr = PatternFill("solid", fgColor="2B4C7E")
    tint_susp = PatternFill("solid", fgColor="FDECEC")
    tint_cert = PatternFill("solid", fgColor="E6F4EA")
    tint_call = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_susp = Font(name="Calibri", size=10, bold=True, color="991B1B")
    f_cert = Font(name="Calibri", size=10, bold=True, color="166534")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med_top = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med_top, bottom=med_top)

    def _page_setup(ws):
        ws.views.sheetView[0].showGridLines = True
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    def _style_table(
        ws, start_row, headers, rows, widths=None, num_fmts=None,
        susp_rows=None, cert_rows=None, hi_rows=None, total_last=False,
        hdr_fill=None, status_col=None, freeze=True,
    ):
        num_fmts = num_fmts or {}
        susp_rows = susp_rows or set()
        cert_rows = cert_rows or set()
        hi_rows = hi_rows or set()
        h_fill = hdr_fill or navy
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(start_row, ci, h)
            c.font = f_hdr
            c.fill = h_fill
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[start_row].height = 28
        for idx, row in enumerate(rows):
            ri = start_row + 1 + idx
            is_tot = total_last and (idx == len(rows) - 1)
            fill = (
                tot_fill if is_tot
                else (tint_susp if idx in susp_rows
                      else (tint_cert if idx in cert_rows
                            else (tint_call if idx in hi_rows
                                  else (zebra if idx % 2 == 1 else None))))
            )
            for ci, val in enumerate(row, start=1):
                c = ws.cell(ri, ci, val)
                if is_tot:
                    c.font = f_bold
                elif status_col and ci == status_col:
                    c.font = f_susp if idx in susp_rows else (f_cert if idx in cert_rows else f_bold)
                elif (idx in susp_rows or idx in cert_rows or idx in hi_rows) and ci == 1:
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
                    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            ws.row_dimensions[ri].height = 21
        if widths:
            for ci, w in enumerate(widths, start=1):
                ws.column_dimensions[get_column_letter(ci)].width = w
        if freeze:
            ws.freeze_panes = f"A{start_row + 1}"

    otab = fig["observatory_table"]
    ord_obs = [r["observatory"] for r in otab]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    n_var = int(fig["cartesian_variant_count"])
    susp_list = [r["observatory"] for r in otab if r["certification_status"] == "SUSPEND"]
    cert_list = [r["observatory"] for r in otab if r["certification_status"] == "CERTIFY"]
    susp_phrase = ", ".join(susp_list[:-1]) + ", and " + susp_list[-1]
    cert_phrase = ", ".join(cert_list[:-1]) + ", and " + cert_list[-1]
    thinnest_row = min(otab, key=lambda r: abs(r["margin_vs_420_h"]))
    min_ms_row = min(otab, key=lambda r: r["margin_to_spread_ratio"])

    # ------------------------------------------------------------------
    # Tab 1: Accreditation_Summary (live formulas linked to Tabs 2-4)
    # ------------------------------------------------------------------
    ws0 = wb.active
    ws0.title = "Accreditation_Summary"
    _page_setup(ws0)
    ws0["A1"] = (
        f"{WD.ORG} ({WD.ORG_SHORT}) | 2027/28 ISO/IEC 17025 Class-A Accreditation Determination"
    )
    ws0["A1"].font = f_title
    ws0["A2"] = (
        f"Accreditation Determination: Suspend Class-A certification for four observatories ({susp_phrase}) "
        f"reaching or exceeding the 420.0 h/yr ceiling under AURCC-ACC-2627 and certify three observatories "
        f"({cert_phrase}), rejecting standard-method pipelines that suspend Copiapo Mesa, Taltal Bluff, "
        f"and Vallenar Basin."
    )
    ws0["A2"].font = f_call
    ws0["A2"].fill = tint_call
    ws0.merge_cells("A2:J2")
    ws0.row_dimensions[2].height = 34
    ws0["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    sum_headers = [
        "Observatory",
        "Region",
        "Elevation (m)",
        "Pyranometer OOT (h/yr)",
        "Enclosure Drift OOT (h/yr)",
        "Spectral Fault OOT (h/yr)",
        "Total 2027/28 OOT (h/yr)",
        "Margin vs 420.0 h",
        "2027/28 Status",
        f"{n_var}-Variant Max Spread (h)",
    ]
    sum_rows = []
    cached = {}
    susp_idx = set()
    cert_idx = set()

    g1_ex = fig.get("step1_golden_exact", fig["step1_golden"])
    g2_ex = fig.get("step2_golden_exact", fig["step2_golden"])
    g3_ex = fig.get("step3_golden_exact", fig["step3_golden"])

    for idx, rec in enumerate(otab):
        ri = 5 + idx
        obs_nm = rec["observatory"]
        if rec["certification_status"] == "SUSPEND":
            susp_idx.add(idx)
        else:
            cert_idx.add(idx)
        sum_rows.append([
            obs_nm,
            rec["region"],
            rec["elevation_m"],
            f"=Pyranometer_Occupancy!C{ri}",
            f"=Enclosure_Thermal_Drift!C{ri}",
            f"=Spectral_Tracker_Faults!C{ri}",
            f"=SUM(D{ri}:F{ri})",
            f"=G{ri}-420",
            f'=IF(G{ri}>=420,"SUSPEND","CERTIFY")',
            rec["family_spread_h"],
        ])
        s1v, s2v, s3v = float(g1_ex[obs_nm]), float(g2_ex[obs_nm]), float(g3_ex[obs_nm])
        tot_exact = s1v + s2v + s3v
        cached[f"D{ri}"] = (f"{s1v:.6f}", False)
        cached[f"E{ri}"] = (f"{s2v:.6f}", False)
        cached[f"F{ri}"] = (f"{s3v:.6f}", False)
        cached[f"G{ri}"] = (f"{tot_exact:.6f}", False)
        cached[f"H{ri}"] = (f"{tot_exact - 420.0:.6f}", False)
        cached[f"I{ri}"] = (rec["certification_status"], True)

    sum_rows.append([
        "NETWORK TOTAL / MEAN",
        "7 Observatories",
        "=AVERAGE(C5:C11)",
        "=SUM(D5:D11)",
        "=SUM(E5:E11)",
        "=SUM(F5:F11)",
        "=SUM(G5:G11)",
        "=AVERAGE(H5:H11)",
        "4 SUSPEND / 3 CERTIFY",
        "=MAX(J5:J11)",
    ])
    cached["C12"] = (f"{sum(r['elevation_m'] for r in otab) / 7.0:.6f}", False)
    s1_all = sum(float(g1_ex[r["observatory"]]) for r in otab)
    s2_all = sum(float(g2_ex[r["observatory"]]) for r in otab)
    s3_all = sum(float(g3_ex[r["observatory"]]) for r in otab)
    tot_all = s1_all + s2_all + s3_all
    cached["D12"] = (f"{s1_all:.6f}", False)
    cached["E12"] = (f"{s2_all:.6f}", False)
    cached["F12"] = (f"{s3_all:.6f}", False)
    cached["G12"] = (f"{tot_all:.6f}", False)
    cached["H12"] = (f"{(tot_all - 7.0 * 420.0) / 7.0:.6f}", False)
    cached["J12"] = (f"{max(r['family_spread_h'] for r in otab):.2f}", False)

    _style_table(
        ws0, 4, sum_headers, sum_rows,
        widths=[23, 16, 14, 20, 21, 20, 21, 17, 23, 21],
        num_fmts={3: "#,##0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "+0.00;-0.00;0.00", 10: "0.00"},
        susp_rows=susp_idx, cert_rows=cert_idx, total_last=True, status_col=9,
    )
    ws0.row_dimensions[12].height = 24

    # Compact live COUNTIF certification tally below summary table (merged C:G for zero clipping)
    ws0["A14"] = "Accreditation Decision Tally"
    ws0["A14"].font = f_sub
    tally_rows = [
        ["Observatories Suspended (Total >= 420.0 h/yr)", '=COUNTIF(I5:I11,"SUSPEND")', ", ".join(susp_list)],
        ["Observatories Certified (Total < 420.0 h/yr)", '=COUNTIF(I5:I11,"CERTIFY")', ", ".join(cert_list)],
        [
            "Minimum Margin Above/Below 420.0 h Ceiling (h)",
            "=MIN(H5,H6,H7,H8,-H9,-H10,-H11)",
            f"{thinnest_row['observatory']} ({thinnest_row['margin_vs_420_h']:+.2f} h; {thinnest_row['margin_to_spread_ratio']:.2f}x max {n_var}-variant spread)",
        ],
    ]
    cached["B16"] = (str(fig["n_suspended"]), False)
    cached["B17"] = (str(fig["n_certified"]), False)
    cached["B18"] = (f"{min(abs(float(g1_ex[r['observatory']]) + float(g2_ex[r['observatory']]) + float(g3_ex[r['observatory']]) - 420.0) for r in otab):.6f}", False)
    _style_table(
        ws0, 15,
        ["Decision Metric", "Value", "Observatories / Basis"],
        tally_rows,
        num_fmts={2: "0.00"},
        hdr_fill=sub_hdr,
        freeze=False,
    )
    ws0["B16"].number_format = "0"
    ws0["B17"].number_format = "0"
    for r_m in range(15, 19):
        ws0.merge_cells(start_row=r_m, start_column=3, end_row=r_m, end_column=7)
        ws0.row_dimensions[r_m].height = 28 if r_m > 15 else 22
        for c_m in range(3, 8):
            ws0.cell(row=r_m, column=c_m).border = bdr

    ws0["A20"] = (
        f"Audit Basis: Compiled {WD.AS_OF} from frozen 2022 to 2026 archives (close {WD.ARCHIVE_CLOSE}) "
        f"under AURCC-ACC-2627. Unweighted sum E_total = E_pyranometer + E_enclosure + E_spectral evaluated "
        f"unrounded; geomagnetic_magnetometer_hourly.csv and seismic_microtremor_survey.csv excluded per "
        f"Section 1.2. All {n_var} Cartesian estimator variants hold the identical call "
        f"({fig['cartesian_flips']} flips; minimum clearance {fig['cartesian_min_clearance_h']:.2f} h)."
    )
    ws0["A20"].font = f_note

    # ------------------------------------------------------------------
    # Tab 2: Pyranometer_Occupancy (Step 1 MMPP MLE + 4-variant table)
    # ------------------------------------------------------------------
    ws1 = wb.create_sheet("Pyranometer_Occupancy")
    _page_setup(ws1)
    ws1["A1"] = "Broadband Pyranometer Availability: 2027/28 Expected Out-of-Tolerance Daylight Hours (2-State MMPP MLE)"
    ws1["A1"].font = f_title
    f1 = fal["F1_log_gap_ratio_contrast"]
    ws1["A2"] = (
        f"Exact 4-parameter continuous-time 2-state MMPP MLE (Palm initial-state weighting) on "
        f"{am['pyranometer_unique_rows']:,} deduplicated verification checks projected onto scheduled 2027/28 "
        f"daylight hours (solar_observing_calendar.csv). Closed-archive F1 log-gap-ratio contrast (Pampa Salar vs "
        f"Vallenar Basin): observed {f1['obs']:+.3f} vs MMPP {f1['golden']:+.3f} (raw, LOCF, midpoint, and "
        f"non-informative CTMC predict {f1['raw_locf_ctmc']:.3f})."
    )
    ws1["A2"].font = f_note

    s1_rows = []
    d1 = fig["step1_diag"]
    b1 = fig["step1_bands"]
    for o in ord_obs:
        s = d1[o]
        s1_rows.append([
            o,
            WD.OBS_META[o]["region"],
            float(g1_ex[o]),
            b1[o][0],
            b1[o][1],
            s["H_2027"],
            s["pi1_pct"],
            s["mu1_over_mu0"],
            s["log_gap_ratio"],
            s["raw_hours"],
            s["midpoint_hours"],
            s["ctmc_hours"],
        ])
    _style_table(
        ws1, 4,
        [
            "Observatory", "Region", "Golden 2027/28 OOT (h)", "Band Low (h)", "Band High (h)",
            "2027/28 Daylight (h)", "MMPP Occupancy pi_1 (%)", "Check Rate Ratio mu1/mu0",
            "Obs Log Gap Ratio", "Raw Fail Share (h)", "Midpoint Weighted (h)", "Non-Info CTMC (h)",
        ],
        s1_rows,
        widths=[20, 14, 19, 13, 13, 18, 19, 19, 16, 16, 18, 17],
        num_fmts={
            3: "0.00", 4: "0.00", 5: "0.00", 6: "#,##0.0",
            7: "0.000", 8: "0.000", 9: "+0.000;-0.000;0.000",
            10: "0.00", 11: "0.00", 12: "0.00",
        },
        hi_rows={ord_obs.index("Pampa Salar"), ord_obs.index("Vallenar Basin")},
    )

    ws1["A14"] = "Admitted Full-5-Year MMPP Estimator Specifications (All 4 Hold Call and Bands)"
    ws1["A14"].font = f_sub
    v1_rows = [
        [v["name"]] + [v["values"][o] for o in ord_obs]
        for v in fig["single_step_variants"] if v["step"] == "step1"
    ]
    _style_table(
        ws1, 15, ["MMPP Specification"] + ord_obs, v1_rows,
        num_fmts={ci: "0.00" for ci in range(2, 2 + len(ord_obs))},
        hdr_fill=sub_hdr, freeze=False,
    )

    # ------------------------------------------------------------------
    # Tab 3: Enclosure_Thermal_Drift (Step 2 Gamma GLM + 4-variant table)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Enclosure_Thermal_Drift")
    _page_setup(ws2)
    ws2["A1"] = "Ventilated Pyrheliometer Enclosures: 2027/28 Thermal-Drift Hours (Gauge-Pressure Sign x Purge Shift GLM)"
    ws2["A1"].font = f_title
    d2 = fig["step2_diag"]
    f2 = fal["F2_stress_relief_log_contrast"]
    ws2["A2"] = (
        f"Log-link Gamma GLM on {am['drift_unique_rows']:,} deduplicated enclosure-quarters ({d2['total_enclosures']} "
        f"enclosures, {d2['hist_pos_per_obs']} pos / {d2['hist_neg_per_obs']} neg per site) interacting per-enclosure "
        f"gauge-pressure sign sgn(supply_kpa - barometric_kpa) from {am['baro_unique_rows']:,} weekly SCADA readings "
        f"({am['baro_hpa_rows']:,} hPa rows converted to kPa) with signed purge shift, scored on 20 active roster enclosures "
        f"over Q1 to Q4. Unsigned |du| R^2 = {d2['unsigned_r2']:.3f}, pooled signed t = {d2['pooled_signed_t']:+.2f}; "
        f"F2 2025-26 stress-vs-relief contrast: obs {f2['obs']:+.3f} vs golden {f2['golden']:+.3f} (unsigned 0.000, pooled {f2['pooled_signed_glm']:.3f})."
    )
    ws2["A2"].font = f_note

    s2_rows = []
    b2 = fig["step2_bands"]
    for o in ord_obs:
        s = d2["by_observatory"][o]
        s2_rows.append([
            o,
            s["elevation_m"],
            float(g2_ex[o]),
            b2[o][0],
            b2[o][1],
            s["mean_baro_kpa"],
            f"{s['active_pos_enc']} Pos / {s['active_neg_enc']} Neg",
            s["planned_purge_shift_pct"],
            s["direct_hours"],
            s["unsigned_glm_hours"],
            s["pooled_signed_hours"],
            s["raw_supply_split_hours"],
        ])
    _style_table(
        ws2, 4,
        [
            "Observatory", "Elevation (m)", "Golden 2027/28 Drift (h)", "Band Low (h)", "Band High (h)",
            "Mean Barometry (kPa)", "2027 Active Polarity", "2027 Purge Shift (%)",
            "Direct Hist Mean (h)", "Unsigned |du| GLM (h)", "Pooled Signed GLM (h)", "Raw Supply Split (h)",
        ],
        s2_rows,
        widths=[20, 13, 20, 13, 13, 18, 18, 17, 17, 18, 18, 17],
        num_fmts={
            2: "#,##0", 3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00",
            8: "+0.0;-0.0;0.0", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00",
        },
        hi_rows={ord_obs.index("Elqui Ridge"), ord_obs.index("Copiapo Mesa")},
    )

    ws2["A14"] = "Admitted Directional-Interaction Specifications (All 4 Hold Call and Bands)"
    ws2["A14"].font = f_sub
    v2_rows = [
        [v["name"]] + [v["values"][o] for o in ord_obs]
        for v in fig["single_step_variants"] if v["step"] == "step2"
    ]
    _style_table(
        ws2, 15, ["Thermal-Drift Model Specification"] + ord_obs, v2_rows,
        num_fmts={ci: "0.00" for ci in range(2, 2 + len(ord_obs))},
        hdr_fill=sub_hdr, freeze=False,
    )
    ws2["A21"] = (
        f"Fitted Gamma GLM Slopes: beta_temp = {d2['beta_temp']:.4f}/C, beta_dust = {d2['beta_dust']:.4f}, "
        f"beta_age = {d2['beta_age']:.4f}/yr, beta_|du| = {d2['beta_abs_du']:.4f}/%, "
        f"beta_sgn(dP)*du = {d2['beta_dir_du']:.4f}/% (mean |dP| = {d2['mean_abs_dp_network_kpa']:.2f} kPa across "
        f"{d2['baro_span_kpa']:.2f} kPa deduped archive barometry span from {d2['baro_min_kpa']:.2f} to {d2['baro_max_kpa']:.2f} kPa)."
    )
    ws2["A21"].font = f_note

    # ------------------------------------------------------------------
    # Tab 4: Spectral_Tracker_Faults (Step 3 De-Synopted Own-Norm Onset)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Spectral_Tracker_Faults")
    _page_setup(ws3)
    ws3["A1"] = "Primary Spectral-Tracker Fault Hours: 2027/28 Originated Hours (De-Synopted Own-Norm Onset Attribution)"
    ws3["A1"].font = f_title
    d3 = fig["step3_diag"]
    f3 = fal["F3_desynopted_ccf_asym_ht"]
    ws3["A2"] = (
        f"Cross-observatory median synoptic aerosol stripping across {am['residuals_unique_rows']:,} deduplicated "
        f"daylight residual hours + quiet-period MAD normalization ([-10, +22] mask) + earliest sustained |z| >= 3.5 "
        f"onset ([-9, +10] window) across {d3['episodes_total']} episodes ({d3['single_alert_episodes']} single-alert, "
        f"{d3['multi_alert_episodes']} multi-alert) scaled by 2027/28 duty ratio. F3 lag-3 CCF asymmetry "
        f"(Huasco->Taltal, causal transfer g_hat = {f3['transfer_gain_ghat']:.3f}): obs {f3['obs']:+.3f} vs golden "
        f"{f3['golden']:+.3f} (earliest/peak rival {f3['earliest_peak_rival']:+.3f}); same-sign own-norm lead "
        f"{f3['same_sign_own_norm_lead_h']:+.2f} h vs alert lead {f3['same_sign_alert_lead_h']:+.2f} h."
    )
    ws3["A2"].font = f_note

    s3_rows = []
    b3 = fig["step3_bands"]
    for o in ord_obs:
        s = d3["by_observatory"][o]
        s3_rows.append([
            o,
            WD.OBS_META[o]["region"],
            float(g3_ex[o]),
            b3[o][0],
            b3[o][1],
            s["raw_sd_wm2"],
            s["quiet_mad_sd_wm2"],
            s["duty_2027"],
            s["direct_raw_alert_hours"],
            s["earliest_alert_hours"],
            s["peak_residual_hours"],
            s["smaller_peak_ofs_hours"],
        ])
    _style_table(
        ws3, 4,
        [
            "Observatory", "Region", "Golden 2027/28 Faults (h)", "Band Low (h)", "Band High (h)",
            "Raw Residual SD (W/m^2)", "Quiet MAD SD (W/m^2)", "2027/28 Duty Ratio",
            "Direct Raw Alerts (h)", "Earliest Alert (h)", "Peak Residual (h)", "Smaller-Peak Rule (h)",
        ],
        s3_rows,
        widths=[20, 14, 21, 13, 13, 19, 18, 16, 17, 16, 16, 18],
        num_fmts={
            3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00",
            8: "0.000", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00",
        },
        hi_rows={ord_obs.index("Huasco Bench"), ord_obs.index("Taltal Bluff")},
    )

    v3_rows = [
        [v["name"]] + [v["values"][o] for o in ord_obs]
        for v in fig["single_step_variants"] if v["step"] == "step3"
    ]
    ws3["A14"] = f"Admitted De-Synopted Own-Norm Onset Specifications (All {len(v3_rows)} Hold Call and Bands)"
    ws3["A14"].font = f_sub
    _style_table(
        ws3, 15, ["Onset Attribution Specification"] + ord_obs, v3_rows,
        num_fmts={ci: "0.00" for ci in range(2, 2 + len(ord_obs))},
        hdr_fill=sub_hdr, freeze=False,
    )

    # ------------------------------------------------------------------
    # Tab 5: Archive_Diagnostics (Conformance, F1-F3 Checks, Method Audit)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Archive_Diagnostics")
    _page_setup(ws4)
    ws4["A1"] = "Archive Conformance Controls, Empirical Consistency Diagnostics (F1-F3), and Methodology Comparison"
    ws4["A1"].font = f_title

    # Block A: Archive conformance (merge E:I for Applied Rule column)
    ws4["A3"] = "1. Historical 2022 to 2026 Archive Conformance Controls (AURCC-ACC-2627 Sections 1.2 and 2.2)"
    ws4["A3"].font = f_sub
    geo_raw = am["geomag_rows"] + am["seismic_rows"]
    geo_dup = am.get("geomag_dup_rows", 0) + am.get("seismic_dup_rows", 0)
    geo_uniq = am.get("geomag_unique_rows", am["geomag_rows"]) + am.get("seismic_unique_rows", am["seismic_rows"])
    conf_rows = [
        ["pyranometer_check_events.csv", am["pyranometer_raw_rows"], am["pyranometer_dup_rows"], am["pyranometer_unique_rows"], "Mixed ISO/DD-MM-YYYY normalized; exact upload retries removed on check_id"],
        ["enclosure_drift_quarterly.csv", am["drift_raw_rows"], am["drift_dup_rows"], am["drift_unique_rows"], "252 enclosures x 20 quarters; dust AOD >= 0.15; mount continuity via enclosure_id"],
        ["manifold_barometry_weekly.csv", am["baro_raw_rows"], am["baro_dup_rows"], am["baro_unique_rows"], f"252 enclosures x 260 Mondays; {am['baro_hpa_rows']:,} hPa rows converted to kPa"],
        ["spectral_alert_events.csv", am["alerts_raw_rows"], am["alerts_dup_rows"], am["alerts_unique_rows"], f"{am['episodes_unique']} unique episode_ids; episode_duration_h credited once to origin"],
        ["spectral_residuals_hourly.csv", am["residuals_raw_rows"], am["residuals_dup_rows"], am["residuals_unique_rows"], "7 observatories x 10,950 clear-sky daylight hours complete"],
        ["Geophysical pad logs (2 files)", geo_raw, geo_dup, geo_uniq, "Excluded from optical accreditation scope per AURCC-ACC-2627 Section 1.2"],
    ]
    _style_table(
        ws4, 4,
        ["Archive File", "Raw Rows", "Duplicate Rows Removed", "Conformed Unique Rows", "Applied AURCC-ACC-2627 Rule"],
        conf_rows,
        num_fmts={2: "#,##0", 3: "#,##0", 4: "#,##0"},
        hdr_fill=navy, freeze=True,
    )
    for r_m in range(4, 11):
        ws4.merge_cells(start_row=r_m, start_column=5, end_row=r_m, end_column=9)
        ws4.row_dimensions[r_m].height = 24 if r_m > 4 else 26
        for c_m in range(5, 10):
            ws4.cell(row=r_m, column=c_m).border = bdr

    # Block B: Closed-archive F1-F3 consistency checks (merge F:I for Assessment)
    ws4["A12"] = "2. Closed-Archive Structural Consistency Checks (AURCC-ACC-2627 Section 6.1)"
    ws4["A12"].font = f_sub
    rms = fal["composite_rms"]
    rat = fal["composite_rms_ratios"]
    fal_rows = [
        ["Observed 2022-2026 Archive", f1["obs"], f2["obs"], f3["obs"], 0.000, "Historical archive benchmark"],
        ["Golden Metrology Pipeline", f1["golden"], f2["golden"], f3["golden"], rms["golden"], "CONSISTENT (lowest normalized RMS across F1, F2, F3)"],
        ["Rigorous Textbook Pipeline", f1["raw_locf_ctmc"], f2["pooled_signed_glm"], f3["earliest_peak_rival"], rms["rigorous"], f"REFUTED ({rat['rigorous_over_golden']:.1f}x higher normalized RMS)"],
        ["Reflex Standard Pipeline", f1["raw_locf_ctmc"], f2["unsigned_glm"], f3["earliest_peak_rival"], rms["reflex"], f"REFUTED ({rat['reflex_over_golden']:.1f}x higher normalized RMS)"],
        ["Direct Raw Archive Averages", f1["raw_locf_ctmc"], f2["unsigned_glm"], f3["direct_rival"], rms["direct"], f"REFUTED ({rat['direct_over_golden']:.1f}x higher normalized RMS)"],
    ]
    _style_table(
        ws4, 13,
        ["Estimation Route", "F1 Log-Gap Contrast", "F2 Stress-Relief Contrast", "F3 Lag-3 CCF Asymmetry", "Composite Norm RMS", "Section 6.1 Assessment"],
        fal_rows,
        num_fmts={2: "+0.000;-0.000;0.000", 3: "+0.000;-0.000;0.000", 4: "+0.000;-0.000;0.000", 5: "0.000"},
        hi_rows={1}, hdr_fill=sub_hdr, freeze=False,
    )
    for r_m in range(13, 19):
        ws4.merge_cells(start_row=r_m, start_column=6, end_row=r_m, end_column=9)
        ws4.row_dimensions[r_m].height = 24 if r_m > 13 else 26
        for c_m in range(6, 10):
            ws4.cell(row=r_m, column=c_m).border = bdr

    # Block C: Alternative methodology totals and call audit
    ws4["A20"] = "3. Alternative Route Audit and Perturbation Stability (2027/28 Combined Total OOT Hours vs 420.0 h Ceiling)"
    ws4["A20"].font = f_sub
    audit_routes = [
        ("golden", "Golden (MMPP + Gauge-Sign GLM + Own-Norm Onset)"),
        ("S1_dropped", "Drop Pyranometer MMPP alone (raw fail share)"),
        ("S2_dropped", "Drop Gauge-Sign interaction alone (unsigned |du| GLM)"),
        ("S3_dropped", "Drop Own-Norm Onset alone (peak residual attribution)"),
        ("rigorous", "Rigorous textbook (CTMC + pooled signed GLM + earliest alert)"),
        ("reflex", "Reflex pipeline (raw fail + unsigned GLM + peak residual)"),
        ("direct", "Direct raw archive means and raw alert sums"),
        ("cutoff", "Threshold cutoffs (12h gap + |du|>=12% + raw 12 W/m^2)"),
        ("generous", "Over-corrected pipeline (3.45x S1 + 2.10x S2 + 1.45x S3)"),
        ("ofs_S1", "Partial S1 fix (midpoint duration weighting)"),
        ("ofs_S2", "Partial S2 fix (raw supply_kpa > median split)"),
        ("ofs_S3", "Partial S3 fix (smaller-peak multi-alert rule)"),
    ]
    ar_rows = []
    for rk, rlbl in audit_routes:
        rd = rt[rk]
        ar_rows.append([rlbl, f"{rd['n_suspended']} Suspended: " + ", ".join(rd["call"])] + [rd["total"][o] for o in ord_obs])
    _style_table(
        ws4, 21,
        ["Methodology Route", "Resulting Suspension Call"] + ord_obs,
        ar_rows,
        num_fmts={ci: "0.00" for ci in range(3, 3 + len(ord_obs))},
        hi_rows={0}, hdr_fill=sub_hdr, freeze=False,
    )
    for r_m in range(22, 22 + len(ar_rows)):
        ws4.row_dimensions[r_m].height = 29
    ws4.column_dimensions["A"].width = 44
    ws4.column_dimensions["B"].width = 48
    for ci in range(3, 3 + len(ord_obs)):
        ws4.column_dimensions[get_column_letter(ci)].width = 16

    ws4["A35"] = (
        f"Sensitivity and Perturbation Summary: {n_var}/{n_var} Cartesian estimator combinations (4 MMPP x 4 Thermal-Drift x "
        f"6 Onset) file the identical 4-Suspended / 3-Certified call (0 flips; min clearance {fig['cartesian_min_clearance_h']:.2f} h; "
        f"min margin/spread {fig['min_margin_to_spread_ratio']:.2f}x at {min_ms_row['observatory']}), and all 6 +/-20% single-step "
        f"forcing perturbations preserve the exact call (min margin {min(p['min_margin_h'] for p in fig['perturbations']):.2f} h)."
    )
    ws4["A35"].font = f_note

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)

    # Inject exact cached values into Accreditation_Summary formula cells before postprocess normalization
    with zipfile.ZipFile(out_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm == "xl/worksheets/sheet1.xml":
            s = data.decode("utf-8")
            for cref, (val, is_str) in cached.items():
                if is_str:
                    s = re.sub(
                        rf'(<c r="{cref}"[^>]*)><f>([^<]*)</f>(?:<v>[^<]*</v>)?</c>',
                        rf'\g<1> t="str"><f>\g<2></f><v>{val}</v></c>',
                        s,
                    )
                else:
                    s = re.sub(
                        rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                        rf'\g<1><v>{val}</v>\g<2>',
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
        creator=WD.PEOPLE["physicist"],
        last_by=WD.PEOPLE["director"],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AURCC 2027/28 Class-A Solar Radiometry Accreditation Verification Workbook",
        excel=True,
        company=WD.ORG,
    )
    return out_path


# ----------------------------------------------------------------------
# Matplotlib Executive Charts (Software=None for audit_containers PASS)
# ----------------------------------------------------------------------

def _chart_total_call(fig):
    rows = list(reversed(fig["observatory_table"]))
    labels = [f"{r['observatory']}\n({r['region']}, {r['elevation_m']:,} m)" for r in rows]
    tot = np.array([r["total_oot_h"] for r in rows])
    sp = np.array([r["family_spread_h"] for r in rows])
    cols = ["#B91C1C" if r["certification_status"] == "SUSPEND" else "#1D6F5A" for r in rows]
    n_var = int(fig["cartesian_variant_count"])

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(11.4, 4.50), dpi=180)
    y = np.arange(len(rows))
    ax.barh(y, tot, height=0.58, color=cols, xerr=sp, error_kw={"ecolor": "#1E293B", "capsize": 3, "lw": 1.1}, zorder=2)
    ax.axvline(420.0, color="#1B365D", linestyle="--", linewidth=1.8, label="AURCC-ACC-2627 Suspension Ceiling (420.0 h/yr)", zorder=3)

    for yi, r in enumerate(rows):
        tag = f"  [{r['certification_status']}  {r['margin_vs_420_h']:+.2f} h]"
        is_susp = r["certification_status"] == "SUSPEND"
        ax.text(
            r["total_oot_h"] + r["family_spread_h"] + 10.0, yi,
            f"{r['total_oot_h']:.2f} h{tag}",
            va="center", fontsize=8.4,
            fontweight="bold" if is_susp else "normal",
            color="#991B1B" if is_susp else "#166534",
            bbox=None if is_susp else dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=4,
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.6, fontweight="bold")
    ax.set_xlim(0, 1020)
    ax.set_xlabel(f"Expected 2027/28 Annual Out-of-Tolerance Measurement Hours (error bars: {n_var}-variant max spread)", fontsize=8.8)
    ax.set_title(
        "Four Observatories Exceed 420.0 h/yr and Require Suspension; Three Retain Active Class-A Status",
        fontsize=10.4, fontweight="bold", color="#1B365D", pad=10,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5, zorder=1)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.2)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _chart_stacked_subsystems(fig):
    rows = list(reversed(fig["observatory_table"]))
    labels = [r["observatory"] for r in rows]
    s1 = np.array([r["pyranometer_oot_h"] for r in rows])
    s2 = np.array([r["enclosure_drift_oot_h"] for r in rows])
    s3 = np.array([r["spectral_fault_oot_h"] for r in rows])

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(11.8, 3.85), dpi=180)
    y = np.arange(len(rows))
    ax.barh(y, s1, height=0.56, color="#1B365D", label="Broadband Pyranometer (MMPP Occupancy)", zorder=2)
    ax.barh(y, s2, left=s1, height=0.56, color="#2A7B88", label="Pyrheliometer Enclosure Thermal Drift (Gauge-Sign GLM)", zorder=2)
    ax.barh(y, s3, left=s1 + s2, height=0.56, color="#D97706", label="Primary Spectral Tracker Faults (De-Synopted Onset)", zorder=2)
    ax.axvline(420.0, color="#B91C1C", linestyle="--", linewidth=1.7, label="420.0 h/yr Suspension Line", zorder=3)

    for yi, r in enumerate(rows):
        tot = r["total_oot_h"]
        ax.text(
            tot + 10.0, yi, f"{tot:.2f} h ({r['certification_status']})",
            va="center", fontsize=8.4, fontweight="bold", color="#1E293B",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.85),
            zorder=4,
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.2, fontweight="bold")
    ax.set_xlim(0, 960)
    ax.set_xlabel("Expected 2027/28 Annual Out-of-Tolerance Hours by Subsystem (h/yr)", fontsize=8.8)
    ax.set_title("Disjoint Subsystem Drivers Across the Seven AURCC Solar Radiometry Observatories", fontsize=10.4, fontweight="bold", color="#1B365D", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5, zorder=1)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _chart_subsystem_compare(fig, step_idx):
    obs = [r["observatory"] for r in fig["observatory_table"]]
    short = [o.replace(" ", "\n") for o in obs]
    rt = fig["routes"]
    x = np.arange(len(obs))
    w = 0.25

    if step_idx == 1:
        g = [fig["step1_golden"][o] for o in obs]
        rg = [rt["rigorous"]["s1"][o] for o in obs]
        rf = [rt["reflex"]["s1"][o] for o in obs]
        title = "Broadband Pyranometer 2027/28 OOT Hours: Exact 2-State MMPP vs Non-Informative CTMC and Raw Share"
        lbls = ("Golden (2-State MMPP MLE)", "Rigorous (Non-Informative CTMC)", "Reflex (Raw Check-Fail Share)")
    elif step_idx == 2:
        g = [fig["step2_golden"][o] for o in obs]
        rg = [rt["rigorous"]["s2"][o] for o in obs]
        rf = [rt["reflex"]["s2"][o] for o in obs]
        title = "Pyrheliometer Enclosure Thermal Drift 2027/28 Hours: Gauge-Sign GLM vs Pooled and Unsigned GLMs"
        lbls = ("Golden (Gauge-Sign x Purge GLM)", "Rigorous (Pooled Signed GLM)", "Reflex (Unsigned |Purge| GLM)")
    else:
        g = [fig["step3_golden"][o] for o in obs]
        rg = [rt["rigorous"]["s3"][o] for o in obs]
        rf = [rt["reflex"]["s3"][o] for o in obs]
        title = "Primary Spectral-Tracker Fault 2027/28 Hours: De-Synopted Own-Norm Onset vs Alert and Peak Rules"
        lbls = ("Golden (De-Synopted Own-Norm Onset)", "Rigorous (Earliest Alert Timestamp)", "Reflex (Peak Residual Attribution)")

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(11.8, 3.65), dpi=180)
    ax.bar(x - w, g, width=w, color="#1B365D", label=lbls[0], zorder=2)
    ax.bar(x, rg, width=w, color="#2A7B88", label=lbls[1], zorder=2)
    ax.bar(x + w, rf, width=w, color="#C85A32", label=lbls[2], zorder=2)
    ymax = max(max(g), max(rg), max(rf))
    for xi, gv in zip(x, g):
        ax.text(xi - w, gv + ymax * 0.018, f"{gv:.1f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#1B365D")
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=8.6, fontweight="bold")
    ax.set_ylabel("Expected 2027/28 OOT Hours (h/yr)", fontsize=8.8)
    ax.set_ylim(0, ymax * 1.28)
    ax.set_title(title, fontsize=10.0, fontweight="bold", color="#1B365D", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5, zorder=1)
    ax.legend(loc="upper center", ncol=3, frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.0)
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
    RED_TXT = RGBColor(0x99, 0x1B, 0x1B)
    GRN_TXT = RGBColor(0x16, 0x65, 0x34)
    SUSP_BG = RGBColor(0xFD, 0xEC, 0xEC)
    CERT_BG = RGBColor(0xE6, 0xF4, 0xEA)

    def _header(slide, title, snum):
        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.70))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(19.5)
        p.font.bold = True
        p.font.color.rgb = NAVY
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.2), Inches(0.28))
        fp = ft.text_frame.paragraphs[0]
        fp.text = (
            f"Andean University Radiometry & Calibration Consortium (AURCC)  |  AURCC-ACC-2627  |  "
            f"Prepared for {WD.PEOPLE['auditor']}  |  Slide {snum} of 6"
        )
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _prose(slide, left, top, width, height, items, pt=11.4):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, txt in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = txt
            p.font.name = "Calibri"
            p.font.size = Pt(pt)
            p.font.color.rgb = TEXT
            p.space_after = Pt(5)

    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    b1, b2, b3 = fig["step1_bands"], fig["step2_bands"], fig["step3_bands"]
    tot = fig["total_golden"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    otab = fig["observatory_table"]
    n_var = int(fig["cartesian_variant_count"])
    min_ms_row = min(otab, key=lambda r: r["margin_to_spread_ratio"])
    susp_items = [f"{r['observatory']} {r['total_oot_h']:.2f} h" for r in otab if r["certification_status"] == "SUSPEND"]
    cert_items = [f"{r['observatory']} {r['total_oot_h']:.2f} h" for r in otab if r["certification_status"] == "CERTIFY"]
    susp_txt = ", ".join(susp_items[:-1]) + ", and " + susp_items[-1]
    cert_txt = ", ".join(cert_items[:-1]) + ", and " + cert_items[-1]

    # Slide 1: Suspension Call + Total OOT Bar Chart (footer cleanly visible at y=7.08)
    s1 = prs.slides.add_slide(blank)
    _header(s1, "Suspend Four AURCC Observatories and Certify Three for 2027/28 Under AURCC-ACC-2627", 1)
    _prose(s1, 0.55, 0.98, 12.2, 0.84, [
        f"Accreditation Call: Suspend Class-A certification for four observatories ({susp_txt}) "
        f"reaching or exceeding 420.0 h/yr and certify three observatories ({cert_txt}), "
        f"rejecting standard-pipeline estimates that invert all six open observatories.",
    ], pt=11.8)
    s1.shapes.add_picture(_chart_total_call(fig), Inches(0.60), Inches(1.90), height=Inches(4.92))

    # Slide 2: Stacked Subsystem Burden (chart bottom 4.92, prose top 5.10)
    s2 = prs.slides.add_slide(blank)
    _header(s2, "Three Independent Measurement Subsystems Separate Six Open Observatories Around 420.0 h/yr", 2)
    s2.shapes.add_picture(_chart_stacked_subsystems(fig), Inches(0.66), Inches(1.00), height=Inches(3.92))
    _prose(s2, 0.55, 5.10, 12.2, 1.80, [
        f"Subsystem Deciding Pairs: Broadband pyranometer availability drives Pampa Salar ({g1['Pampa Salar']:.2f} h) above "
        f"the 420.0 h ceiling while keeping Vallenar Basin ({g1['Vallenar Basin']:.2f} h) certified. Pyrheliometer enclosure "
        f"thermal drift pushes Elqui Ridge ({g2['Elqui Ridge']:.2f} h) over the line while relieving Copiapo Mesa "
        f"({g2['Copiapo Mesa']:.2f} h). Primary spectral-tracker fault attribution pushes Huasco Bench ({g3['Huasco Bench']:.2f} h) "
        f"into suspension while clearing Taltal Bluff ({g3['Taltal Bluff']:.2f} h). Atacama Crest ({tot['Atacama Crest']:.2f} h) "
        f"exceeds 420.0 h across every methodology.",
    ], pt=11.5)

    # Slide 3: Step 1 Pyranometer MMPP (chart bottom 4.70, prose top 4.86)
    s3 = prs.slides.add_slide(blank)
    d1_ps = fig["step1_diag"]["Pampa Salar"]
    d1_vb = fig["step1_diag"]["Vallenar Basin"]
    f1 = fal["F1_log_gap_ratio_contrast"]
    _header(s3, f"Pyranometers: State-Dependent Check Intensity Lifts Pampa Salar ({g1['Pampa Salar']:.2f} h) and Clears Vallenar Basin ({g1['Vallenar Basin']:.2f} h)", 3)
    s3.shapes.add_picture(_chart_subsystem_compare(fig, 1), Inches(0.68), Inches(1.00), height=Inches(3.70))
    _prose(s3, 0.55, 4.86, 12.2, 2.08, [
        f"Finding: Verification check arrivals depend strongly on the latent calibration state: Pampa Salar shows "
        f"fault-suppressed check arrivals (mu1/mu0 = {d1_ps['mu1_over_mu0']:.3f}, log gap ratio {d1_ps['log_gap_ratio']:+.3f}), "
        f"raising true 2027/28 occupancy to {g1['Pampa Salar']:.2f} h (band {b1['Pampa Salar'][0]:.2f} to {b1['Pampa Salar'][1]:.2f} h) "
        f"vs raw {d1_ps['raw_hours']:.2f} h and non-informative CTMC {d1_ps['ctmc_hours']:.2f} h. Vallenar Basin shows "
        f"fault-accelerated check arrivals (mu1/mu0 = {d1_vb['mu1_over_mu0']:.3f}, log gap ratio {d1_vb['log_gap_ratio']:+.3f}), "
        f"reducing true occupancy to {g1['Vallenar Basin']:.2f} h (band {b1['Vallenar Basin'][0]:.2f} to {b1['Vallenar Basin'][1]:.2f} h) "
        f"vs raw {d1_vb['raw_hours']:.2f} h and CTMC {d1_vb['ctmc_hours']:.2f} h.",
        f"Empirical Verification (F1): Closed-archive log-gap-ratio contrast is {f1['obs']:+.3f}; 2-state MMPP MLE (Palm "
        f"initial-state weighting) matches at {f1['golden']:+.3f} vs raw, LOCF, midpoint, and CTMC predicting {f1['raw_locf_ctmc']:.3f}.",
    ], pt=10.8)

    # Slide 4: Step 2 Enclosure Thermal Drift (chart bottom 4.70, prose top 4.86)
    s4 = prs.slides.add_slide(blank)
    d2 = fig["step2_diag"]
    d2_er = d2["by_observatory"]["Elqui Ridge"]
    d2_cm = d2["by_observatory"]["Copiapo Mesa"]
    f2 = fal["F2_stress_relief_log_contrast"]
    _header(s4, f"Pyrheliometer Enclosures: Gauge-Pressure Sign Separates Elqui Ridge ({g2['Elqui Ridge']:.2f} h) from Copiapo Mesa ({g2['Copiapo Mesa']:.2f} h)", 4)
    s4.shapes.add_picture(_chart_subsystem_compare(fig, 2), Inches(0.68), Inches(1.00), height=Inches(3.70))
    _prose(s4, 0.55, 4.86, 12.2, 2.08, [
        f"Finding: Historical 2022 to 2026 enclosures split {d2['hist_pos_per_obs']} positive / {d2['hist_neg_per_obs']} "
        f"negative per site ({d2['total_enclosures']} housings total), cancelling pooled signed purge slopes (pooled t = "
        f"{d2['pooled_signed_t']:+.2f}) while unsigned |purge_shift| achieves R^2 = {d2['unsigned_r2']:.3f}. Subtracting "
        f"station barometric pressure (deduped means {d2['baro_min_kpa']:.2f} to {d2['baro_max_kpa']:.2f} kPa) exposes the "
        f"+-1.25 kPa differential sign (beta_dir = {d2['beta_dir_du']:.4f}/%). On the 2027/28 roster, Elqui Ridge "
        f"({d2_er['active_pos_enc']} pos / {d2_er['active_neg_enc']} neg at +{d2_er['planned_purge_shift_pct']:.0f}%) reaches "
        f"{g2['Elqui Ridge']:.2f} h (band {b2['Elqui Ridge'][0]:.2f} to {b2['Elqui Ridge'][1]:.2f} h) while Copiapo Mesa "
        f"({d2_cm['active_pos_enc']} pos / {d2_cm['active_neg_enc']} neg at +{d2_cm['planned_purge_shift_pct']:.0f}%) drops "
        f"to {g2['Copiapo Mesa']:.2f} h (band {b2['Copiapo Mesa'][0]:.2f} to {b2['Copiapo Mesa'][1]:.2f} h).",
        f"Empirical Verification (F2): 2025 to 2026 stress-vs-relief log residual contrast is {f2['obs']:+.3f}; gauge-sign GLM "
        f"matches at {f2['golden']:+.3f} vs {f2['unsigned_glm']:.3f} (unsigned) and {f2['pooled_signed_glm']:.3f} (pooled signed).",
    ], pt=10.6)

    # Slide 5: Step 3 Spectral Tracker Faults (chart bottom 4.70, prose top 4.86)
    s5 = prs.slides.add_slide(blank)
    d3 = fig["step3_diag"]
    d3_hb = d3["by_observatory"]["Huasco Bench"]
    d3_tb = d3["by_observatory"]["Taltal Bluff"]
    f3 = fal["F3_desynopted_ccf_asym_ht"]
    _header(s5, f"Spectral Trackers: De-Synopted Onsets Attribute {g3['Huasco Bench']:.2f} h to Huasco Bench and {g3['Taltal Bluff']:.2f} h to Taltal Bluff", 5)
    s5.shapes.add_picture(_chart_subsystem_compare(fig, 3), Inches(0.68), Inches(1.00), height=Inches(3.70))
    _prose(s5, 0.55, 4.86, 12.2, 2.08, [
        f"Finding: Shared Andean clear-sky aerosol variability masks raw hourly correlations across the {am['residuals_unique_rows']:,} "
        f"daylight records, while uniform 15.0 W/m^2 alarms trip earlier and peak higher at noisy high-gain downstream trackers "
        f"(Taltal Bluff quiet MAD SD {d3_tb['quiet_mad_sd_wm2']:.2f} W/m^2) than at quiet slow-ramping upstream benches "
        f"(Huasco Bench quiet MAD SD {d3_hb['quiet_mad_sd_wm2']:.2f} W/m^2). Stripping the cross-station median synoptic field "
        f"and dating each of the {d3['episodes_total']} episodes by earliest sustained |z| >= 3.5 departure ([-9, +10] window) assigns "
        f"{g3['Huasco Bench']:.2f} h to Huasco Bench (band {b3['Huasco Bench'][0]:.2f} to {b3['Huasco Bench'][1]:.2f} h vs earliest "
        f"alert {d3_hb['earliest_alert_hours']:.2f} h) and {g3['Taltal Bluff']:.2f} h to Taltal Bluff (band {b3['Taltal Bluff'][0]:.2f} "
        f"to {b3['Taltal Bluff'][1]:.2f} h vs earliest alert {d3_tb['earliest_alert_hours']:.2f} h).",
        f"Empirical Verification (F3): De-synopted lag-3 CCF asymmetry (u_T(t) = {f3['transfer_gain_ghat']:.3f} * u_H(t - 3)) is "
        f"{f3['obs']:+.3f} vs golden {f3['golden']:+.3f} (alert/peak rivals {f3['earliest_peak_rival']:+.3f}); same-sign own-norm lead "
        f"is {f3['same_sign_own_norm_lead_h']:+.2f} h vs alert timestamp lead {f3['same_sign_alert_lead_h']:+.2f} h.",
    ], pt=10.6)

    # Slide 6: Final Accreditation Registry Table & Sensitivity Verification
    s6 = prs.slides.add_slide(blank)
    _header(s6, "2027/28 Class-A Accreditation Registry, Archive Conformance, and Sensitivity Verification", 6)

    rows_t = [[
        "Observatory", "Region", "Elev (m)", "Pyranometer", "Enclosure", "Spectral",
        "Total OOT", "vs 420.0 h", "Status", "M/S Ratio",
    ]] + [
        [
            r["observatory"],
            r["region"],
            f"{r['elevation_m']:,}",
            f"{r['pyranometer_oot_h']:.2f}",
            f"{r['enclosure_drift_oot_h']:.2f}",
            f"{r['spectral_fault_oot_h']:.2f}",
            f"{r['total_oot_h']:.2f}",
            f"{r['margin_vs_420_h']:+.2f}",
            r["certification_status"],
            f"{r['margin_to_spread_ratio']:.2f}x",
        ]
        for r in fig["observatory_table"]
    ]
    tbl_s = s6.shapes.add_table(len(rows_t), 10, Inches(0.55), Inches(1.10), Inches(12.2), Inches(3.85))
    tbl = tbl_s.table
    col_w = [1.80, 1.18, 0.88, 1.32, 1.10, 1.02, 1.12, 1.12, 1.18, 1.48]
    for ci, cw in enumerate(col_w):
        tbl.columns[ci].width = Inches(cw)

    for ri, rdata in enumerate(rows_t):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(10.5 if ri > 0 else 10.4)
            p.alignment = PP_ALIGN.LEFT if ci in (0, 1, 8) else PP_ALIGN.RIGHT
            if ri == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
                p.font.bold = True
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif rdata[8] == "SUSPEND":
                cell.fill.solid()
                cell.fill.fore_color.rgb = SUSP_BG
                p.font.bold = ci in (0, 6, 8)
                p.font.color.rgb = RED_TXT if ci == 8 else TEXT
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = CERT_BG
                p.font.bold = ci in (0, 6, 8)
                p.font.color.rgb = GRN_TXT if ci == 8 else TEXT

    rms = fal["composite_rms"]
    rat = fal["composite_rms_ratios"]
    _prose(s6, 0.55, 5.15, 12.2, 1.75, [
        f"Sensitivity and Perturbation Verification: All {n_var} Cartesian estimator combinations "
        f"(4 MMPP x 4 Thermal-Drift x 6 Onset) hold the identical 4-Suspended / 3-Certified call with {fig['cartesian_flips']} "
        f"flips, minimum clearance {fig['cartesian_min_clearance_h']:.2f} h, and minimum margin-to-spread ratio "
        f"{fig['min_margin_to_spread_ratio']:.2f}x ({min_ms_row['observatory']}). All six +/-20% forcing perturbations preserve "
        f"the call. Composite closed-archive F1-F3 normalized RMS is {rms['golden']:.3f} vs {rms['direct']:.3f} direct "
        f"({rat['direct_over_golden']:.1f}x) and {rms['rigorous']:.3f} rigorous/reflex ({rat['rigorous_over_golden']:.1f}x).",
        f"Archive Controls (AURCC-ACC-2627 Sections 1.2 and 2.2): Deduplicated {am['pyranometer_unique_rows']:,} pyranometer "
        f"checks, {am['drift_unique_rows']:,} enclosure-quarters (252 housings), {am['baro_unique_rows']:,} weekly SCADA rows "
        f"({am['baro_hpa_rows']:,} hPa converted to kPa), {am['alerts_unique_rows']:,} spectral alert rows ({am['episodes_unique']} "
        f"episodes), and {am['residuals_unique_rows']:,} hourly clear-sky residuals; geomagnetic and seismic logs excluded.",
    ], pt=10.9)

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["pptx"]]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PEOPLE["physicist"],
        last_by=WD.PEOPLE["auditor"],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="AURCC 2027/28 Class-A Solar Radiometry Accreditation Briefing",
        company=WD.ORG,
    )
    return out_path


def main():
    if os.path.isdir(WD.GOLDEN_DIR):
        shutil.rmtree(WD.GOLDEN_DIR)
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)
    fig = _load_figures()
    pc = _write_csv(WD.GOLDEN_DIR, fig)
    px = _write_xlsx(WD.GOLDEN_DIR, fig)
    pp = _write_pptx(WD.GOLDEN_DIR, fig)
    postprocess.own_mtimes(WD.GOLDEN_DIR, WD.GOLDEN_MTIMES)
    for p in (pc, px, pp):
        print(f"Wrote {os.path.basename(p)} ({os.path.getsize(p):,} bytes)")


if __name__ == "__main__":
    main()
