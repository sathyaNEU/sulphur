#!/usr/bin/env python3
"""Stage 3 golden deliverable builder and archive packager for task4 v21 (Alouette Geospatial AI Inc.).

Produces:
  - golden/alouette_fy2027_scaling_forecast.xlsx (5 domain-native tabs with live Excel formulas, normalized via postprocess.py)
  - golden/alouette_fy2027_deployment_brief.pptx (6 executive 16:9 slides with stripped high-DPI Matplotlib charts, normalized via postprocess.py)
  - target.zip & golden.zip with distinct authentic per-file timestamps via postprocess.own_mtimes + zip_folder
"""
import datetime as dt
import io
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import postprocess  # noqa: E402

ORG = "Alouette Geospatial AI Inc."

NAVY = RGBColor(0x0F, 0x3D, 0x5E)
TEAL = RGBColor(0x0E, 0x74, 0x90)
GREEN = RGBColor(0x15, 0x80, 0x3D)
CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
AMBER = RGBColor(0xB4, 0x53, 0x09)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
BORDER_RGB = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

# Distinct authentic per-file UTC timestamps (Canadian EST business hours <= 2026-12-08)
TARGET_STAMPS = {
    "pipeline_stage_audit_2026.html": dt.datetime(2026, 11, 24, 19, 20, 14, tzinfo=dt.timezone.utc),
    "municipal_amalgamations_2025.csv": dt.datetime(2026, 11, 26, 15, 11, 38, tzinfo=dt.timezone.utc),
    "cadastral_parcel_density_2026.tsv": dt.datetime(2026, 11, 27, 16, 42, 22, tzinfo=dt.timezone.utc),
    "cluster_power_pue_2025_2026.csv": dt.datetime(2026, 12, 3, 14, 17, 46, tzinfo=dt.timezone.utc),
    "ground_station_antenna_maintenance_2025_2026.xml": dt.datetime(2026, 12, 4, 15, 53, 12, tzinfo=dt.timezone.utc),
    "ground_station_fpga_schedule_2025_2026.json": dt.datetime(2026, 12, 4, 18, 29, 4, tzinfo=dt.timezone.utc),
    "v4_swath_ingest_ledger_2024_2026.csv": dt.datetime(2026, 12, 5, 15, 8, 52, tzinfo=dt.timezone.utc),
    "v4_eval_parcel_scores_2025_2026.parquet": dt.datetime(2026, 12, 5, 19, 41, 18, tzinfo=dt.timezone.utc),
    "specfuse_shadow_telemetry_2025_2026.csv": dt.datetime(2026, 12, 6, 16, 22, 36, tzinfo=dt.timezone.utc),
    "l1b_raw_downlink_radiometry_2025_2026.tsv": dt.datetime(2026, 12, 6, 17, 54, 10, tzinfo=dt.timezone.utc),
    "geoformer_training_benchmarks_2024_2026.csv": dt.datetime(2026, 12, 7, 14, 33, 28, tzinfo=dt.timezone.utc),
    "model_compute_registry_2024_2026.jsonl": dt.datetime(2026, 12, 7, 16, 19, 44, tzinfo=dt.timezone.utc),
    "benchmark_rater_panels_2025_2026.parquet": dt.datetime(2026, 12, 7, 20, 7, 16, tzinfo=dt.timezone.utc),
    "alouette_fy27_release_charter.txt": dt.datetime(2026, 12, 8, 14, 15, 0, tzinfo=dt.timezone.utc),
}

# Distinct golden stamps strictly after as-of 2026-12-08 and before ship day
XLSX_CREATED = "2026-12-10T14:22:00Z"
XLSX_MODIFIED = "2026-12-11T16:48:00Z"
XLSX_STAMP = dt.datetime(2026, 12, 11, 16, 48, 12, tzinfo=dt.timezone.utc)

PPTX_CREATED = "2026-12-11T18:10:00Z"
PPTX_MODIFIED = "2026-12-12T15:34:00Z"
PPTX_STAMP = dt.datetime(2026, 12, 12, 15, 34, 24, tzinfo=dt.timezone.utc)


def _fig_to_clean_png_bytes(fig):
    raw = io.BytesIO()
    fig.savefig(raw, format="png", dpi=180, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)
    raw.seek(0)
    im = Image.open(raw).convert("RGB")
    clean = io.BytesIO()
    im.save(clean, format="PNG", optimize=False)
    return clean.getvalue()


def _style_sheet(ws, header_row, max_col, widths):
    hdr_fill = PatternFill("solid", fgColor="0F3D5E")
    hdr_font = Font(name="Calibri", size=10.5, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1E293B")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for c in range(1, max_col + 1):
        cell = ws.cell(row=header_row, column=c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[header_row].height = 28

    for r in range(header_row + 1, ws.max_row + 1):
        for c in range(1, max_col + 1):
            cell = ws.cell(row=r, column=c)
            if cell.font == Font() or not cell.font.bold:
                cell.font = body_font
            cell.border = border
            if (r - header_row) % 2 == 0 and cell.fill.fill_type is None:
                cell.fill = zebra_fill
            if c == 1:
                cell.alignment = Alignment(horizontal="left", vertical="center")
            elif cell.alignment.horizontal is None:
                cell.alignment = Alignment(horizontal="right", vertical="center")

    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.freeze_panes = f"A{header_row + 1}"
    ws.views.sheetView[0].showGridLines = True


def build_workbook(figures, out_path):
    wb = openpyxl.Workbook()
    verts = figures["verticals"]
    ps = figures["panel_stats"]
    sens = figures["sensitivity"]
    routes = figures["routes"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]

    title_font = Font(name="Calibri", size=13.5, bold=True, color="0F3D5E")
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F3D5E")
    deploy_fill = PatternFill("solid", fgColor="DCFCE7")
    deploy_font = Font(name="Calibri", size=10, bold=True, color="15803D")
    hold_fill = PatternFill("solid", fgColor="FEE2E2")
    hold_font = Font(name="Calibri", size=10, bold=True, color="B91C1C")

    # -------------------------------------------------------------------------
    # Sheet 1: Deployment Decision (live Excel formulas!)
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Deployment Decision"
    ws1["A1"] = "Alouette Geospatial AI Inc. - FY2027 GeoFormer-v5 Production Rollout Qualification"
    ws1["A1"].font = title_font
    ws1["A2"] = (
        "Recommendation: DEPLOY GeoFormer-v5 for Laurentian-Flood and Coastal-Delta; "
        "HOLD Prairie-Wheat and Boreal-Timber (As-Of 2026-12-08, Standard ALOUETTE-REL-2027-01)."
    )
    ws1["A2"].font = bold_font

    headers1 = [
        "Vertical", "SLA Ceiling (%)", "Unseen Baseline (e_base)", "SE_log(e_base)",
        "SpecFuse Multiplier (rho_pipe)", "SE_log(rho_pipe)", "12B/1.8B Scale Ratio (phi_scale)",
        "SE_log(phi_scale)", "FY2027 Point Error (%)", "Total SE_log",
        "FY2027 90% Upper Bound (%)", "Ceiling Headroom (pp)", "Rollout Decision",
    ]
    ws1.append([])
    ws1.append(headers1)  # Row 4
    for i, vr in enumerate(verts):
        r = 5 + i
        ws1.cell(r, 1, vr["vertical"])
        ws1.cell(r, 2, vr["sla_ceiling_pct"]).number_format = '0.00'
        ws1.cell(r, 3, vr["e_base"]).number_format = '0.0000'
        ws1.cell(r, 4, vr["e_base_se_log"]).number_format = '0.0000'
        ws1.cell(r, 5, vr["rho_pipe"]).number_format = '0.0000'
        ws1.cell(r, 6, vr["rho_pipe_se_log"]).number_format = '0.0000'
        ws1.cell(r, 7, vr["phi_scale"]).number_format = '0.0000'
        ws1.cell(r, 8, vr["phi_scale_se_log"]).number_format = '0.0000'
        ws1.cell(r, 9, f"=100*C{r}*E{r}*G{r}").number_format = '0.00'
        ws1.cell(r, 10, f"=SQRT(D{r}^2+F{r}^2+H{r}^2)").number_format = '0.0000'
        ws1.cell(r, 11, f"=I{r}*EXP(1.2815515655446004*J{r})").number_format = '0.00'
        ws1.cell(r, 12, f"=B{r}-K{r}").number_format = '+0.00;-0.00;0.00'
        c_dec = ws1.cell(r, 13, f'=IF(K{r}<=B{r},"DEPLOY","HOLD")')
        c_dec.alignment = Alignment(horizontal="center", vertical="center")
        if vr["decision"] == "DEPLOY":
            c_dec.fill = deploy_fill
            c_dec.font = deploy_font
        else:
            c_dec.fill = hold_fill
            c_dec.font = hold_font

    _style_sheet(ws1, 4, 13, [20, 14, 16, 13, 17, 14, 17, 14, 16, 12, 17, 16, 15])

    # Governance & pinned parameters notes below the decision table
    ws1.cell(10, 1, "Pinned Charter Parameters & Audit Scope").font = bold_font
    notes = [
        ("Standard", "ALOUETTE-REL-2027-01 (effective 2026-12-08); FY2027 service window 2027-04-01 through 2028-03-31"),
        ("Model Scale", "Incumbent GeoFormer-v4 (1.8B params, 16.0B tokens) vs Target GeoFormer-v5 (12.0B params, 96.0B tokens)"),
        ("Upper Bound Rule", "Log-normal one-sided 90% quantile multiplier z_90 = 1.28155; DEPLOY iff U_90 <= SLA ceiling"),
        ("Conformed Archive", f"{ps['total_committed_hits']:,} committed swath hits ({ps['superseded_swath_rows']:,} superseded & {ps['aborted_swath_rows']:,} aborted excluded); {ps['eval_parcel_rows']:,} evaluated parcels; {ps['active_shadow_scenes']:,} paired shadow scenes; {ps['scaling_runs']} scaling runs; {ps['qa_panel_rows']:,} QA panel tiles"),
        ("Excluded Operational Logs", "Cluster power/PUE and antenna preventive maintenance records sit outside SLA error qualification"),
    ]
    for idx_n, (k_n, v_n) in enumerate(notes, start=11):
        ws1.cell(idx_n, 1, k_n).font = bold_font
        ws1.cell(idx_n, 2, v_n).alignment = Alignment(horizontal="left", vertical="center")

    # -------------------------------------------------------------------------
    # Sheet 2: Parcel Linkage
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Parcel Linkage")
    ws2["A1"] = "GeoFormer-v4 Unseen-Parcel Baseline Error via Occupancy-Deconvolved Entity Linkage"
    ws2["A1"].font = title_font
    ws2["A2"] = (
        f"Conformed across {ps['cadastral_strata']:,} cadastral strata after MGRS canonicalization "
        f"({ps['drifted_mgrs_rows']:,} drifted swath rows) and {ps['amalgamation_count']} FY2025 municipal amalgamations."
    )
    ws2["A2"].font = sub_font

    headers2 = [
        "Vertical", "Unseen Baseline (e_base)", "Jackknife SE_log", "Overlap Retention (kappa)",
        "Raw Evaluated Error", "Drop K_z >= 1 Collisions", "Marginal Stratum Reweight",
        "12-Variant Min", "12-Variant Max", "Graded Band",
    ]
    ws2.append([])
    ws2.append(headers2)
    band_map1 = {
        "Prairie-Wheat": f"{s1['Prairie_band'][0]:.4f} to {s1['Prairie_band'][1]:.4f}",
        "Laurentian-Flood": "Diagnostic (not separately graded)",
        "Boreal-Timber": f"{s1['Boreal_band'][0]:.4f} to {s1['Boreal_band'][1]:.4f}",
        "Coastal-Delta": f"{s1['Coastal_band'][0]:.4f} to {s1['Coastal_band'][1]:.4f}",
    }
    for i, vr in enumerate(verts):
        r = 5 + i
        v = vr["vertical"]
        vvals = list(s1["variants_by_vertical"][v].values())
        ws2.cell(r, 1, v)
        ws2.cell(r, 2, vr["e_base"]).number_format = "0.0000"
        ws2.cell(r, 3, vr["e_base_se_log"]).number_format = "0.0000"
        ws2.cell(r, 4, vr["kappa_overlap_retention"]).number_format = "0.0000"
        ws2.cell(r, 5, vr["e_base_raw"]).number_format = "0.0000"
        ws2.cell(r, 6, vr["e_base_drop_k"]).number_format = "0.0000"
        ws2.cell(r, 7, vr["e_base_marginal_reweight"]).number_format = "0.0000"
        ws2.cell(r, 8, min(vvals)).number_format = "0.0000"
        ws2.cell(r, 9, max(vvals)).number_format = "0.0000"
        ws2.cell(r, 10, band_map1[v]).alignment = Alignment(horizontal="center", vertical="center")
    _style_sheet(ws2, 4, 10, [20, 17, 15, 17, 16, 17, 18, 14, 14, 28])

    ws2.cell(10, 1, "Occupancy Diagnostic (Prairie-Wheat within K_z >= 1 strata)").font = bold_font
    ws2.cell(11, 1, "Low occupancy (p_ov < 0.15) empirical error").font = bold_font
    ws2.cell(11, 2, s1["Prairie_ref_low_pov"]).number_format = "0.0000"
    ws2.cell(12, 1, "High occupancy (p_ov >= 0.55) empirical error").font = bold_font
    ws2.cell(12, 2, s1["Prairie_ref_hi_pov"]).number_format = "0.0000"

    # -------------------------------------------------------------------------
    # Sheet 3: SpecFuse Attribution
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("SpecFuse Attribution")
    ws3["A1"] = "SpecFuse-v2 Causal Error Multiplier from Pre-Fusion L1B Downlink Radiometry"
    ws3["A1"].font = title_font
    ws3["A2"] = (
        f"Paired {ps['active_shadow_scenes']:,} active shadow scenes ({ps['superseded_shadow_rows']:,} superseded pulls removed; "
        f"{ps['calibration_l1b_rows']:,} unscheduled L1B calibration passes excluded); downlink_utc precedes telemetry_write_utc by "
        f"{ps['min_stage_lag_min']:.1f} to {ps['max_stage_lag_min']:.1f} min."
    )
    ws3["A2"].font = sub_font

    headers3 = [
        "Vertical", "Pre-Fusion AIPW (rho_pipe)", "AIPW SE_log", "FPGA-Slot 2SLS IV",
        "Kitchen-Sink Telemetry AIPW", "Unadjusted Ratio", "Drop SNR Only", "No-L1B Controls",
        "Berkson Corr r(T, L1B_SNR | Post)", "R^2 Kitchen-Sink", "R^2 Pre-Fusion", "13-Variant Range",
    ]
    ws3.append([])
    ws3.append(headers3)
    for i, vr in enumerate(verts):
        r = 5 + i
        v = vr["vertical"]
        vvals = list(s2["variants_by_vertical"][v].values())
        ws3.cell(r, 1, v)
        ws3.cell(r, 2, vr["rho_pipe"]).number_format = "0.0000"
        ws3.cell(r, 3, vr["rho_pipe_se_log"]).number_format = "0.0000"
        ws3.cell(r, 4, vr["rho_pipe_iv"]).number_format = "0.0000"
        ws3.cell(r, 5, vr["rho_pipe_ks_aipw"]).number_format = "0.0000"
        ws3.cell(r, 6, vr["rho_pipe_unadjusted"]).number_format = "0.0000"
        ws3.cell(r, 7, vr["rho_pipe_drop_snr_only"]).number_format = "0.0000"
        ws3.cell(r, 8, vr["rho_pipe_no_l1b"]).number_format = "0.0000"
        ws3.cell(r, 9, vr["berkson_corr"]).number_format = "+0.000;-0.000;0.000"
        ws3.cell(r, 10, vr["r2_kitchen_sink"]).number_format = "0.000"
        ws3.cell(r, 11, vr["r2_prefusion"]).number_format = "0.000"
        ws3.cell(r, 12, f"{min(vvals):.4f} to {max(vvals):.4f}").alignment = Alignment(horizontal="center", vertical="center")
    _style_sheet(ws3, 4, 12, [20, 17, 12, 15, 18, 14, 14, 14, 20, 14, 13, 18])

    # -------------------------------------------------------------------------
    # Sheet 4: Scaling Ladder
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Scaling Ladder")
    ws4["A1"] = "GeoFormer-v5 (12B / 96B) vs GeoFormer-v4 (1.8B / 16B) Cross-Modality Deconvolved Scaling"
    ws4["A1"].font = title_font
    ws4["A2"] = (
        f"318 historical scaling runs ({ps['scaling_ladder_rows']:,} vertical scores) inverted via 3-block Kruskal MLE "
        f"on {ps['qa_panel_rows']:,} four-rater cross-modality QA tile reviews across {ps['qa_anchors_per_vertical']} anchor checkpoints per vertical."
    )
    ws4["A2"].font = sub_font

    headers4 = [
        "Vertical", "Kruskal Chinchilla Ratio (phi_scale)", "Bootstrap SE_log",
        "Direct Observed Ratio", "4-Rater Dawid-Skene Ratio", "3-Rater Majority Vote Ratio",
        "v4 True Error (Kruskal)", "v4 Observed Tagger Error", "v4 Dawid-Skene Error",
        "Kruskal G^2 (20 df)", "Dawid-Skene G^2 (30 df)", "13-Variant phi Range",
    ]
    ws4.append([])
    ws4.append(headers4)
    for i, vr in enumerate(verts):
        r = 5 + i
        v = vr["vertical"]
        vvals = list(s3["variants_by_vertical"][v].values())
        ws4.cell(r, 1, v)
        ws4.cell(r, 2, vr["phi_scale"]).number_format = "0.0000"
        ws4.cell(r, 3, vr["phi_scale_se_log"]).number_format = "0.0000"
        ws4.cell(r, 4, vr["phi_scale_direct_obs"]).number_format = "0.0000"
        ws4.cell(r, 5, vr["phi_scale_dawid_skene"]).number_format = "0.0000"
        ws4.cell(r, 6, vr["phi_scale_majority_vote"]).number_format = "0.0000"
        ws4.cell(r, 7, vr["v4_true_error"]).number_format = "0.0000"
        ws4.cell(r, 8, vr["v4_obs_error"]).number_format = "0.0000"
        ws4.cell(r, 9, vr["v4_ds_error"]).number_format = "0.0000"
        ws4.cell(r, 10, vr["g2_kruskal_20df"]).number_format = "0.0"
        ws4.cell(r, 11, vr["g2_dawid_skene_30df"]).number_format = "#,##0.0"
        ws4.cell(r, 12, f"{min(vvals):.4f} to {max(vvals):.4f}").alignment = Alignment(horizontal="center", vertical="center")
    _style_sheet(ws4, 4, 12, [20, 20, 14, 16, 18, 18, 16, 17, 16, 15, 17, 18])

    # -------------------------------------------------------------------------
    # Sheet 5: Sensitivity (clean executive sensitivity & comparative pipelines)
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("Sensitivity")
    ws5["A1"] = "Estimation-Uncertainty Sensitivity Ranges, Flip Thresholds, and Comparative Pipelines"
    ws5["A1"].font = title_font
    ws5["A2"] = "Valid estimator ranges confirm decision stability across every vertical; alternative pipelines cross SLA ceilings."
    ws5["A2"].font = sub_font

    headers5 = [
        "Vertical", "SLA Ceiling (%)", "Primary U_90 (%)", "Single-Step Min U_90 (%)",
        "Single-Step Max U_90 (%)", "Joint Spec Min U_90 (%)", "Joint Spec Max U_90 (%)",
        "Relative Shift to Flip (%)", "Decision",
    ]
    ws5.append([])
    ws5.append(headers5)
    for i, vr in enumerate(verts):
        r = 5 + i
        v = vr["vertical"]
        ss = sens["single_step_u90_range"][v]
        cs = sens["full_sample_u90_range"][v]
        fp = sens["flip_points"][v]
        ws5.cell(r, 1, v)
        ws5.cell(r, 2, vr["sla_ceiling_pct"]).number_format = "0.00"
        ws5.cell(r, 3, vr["fy2027_u90_pct"]).number_format = "0.00"
        ws5.cell(r, 4, ss[0]).number_format = "0.00"
        ws5.cell(r, 5, ss[1]).number_format = "0.00"
        ws5.cell(r, 6, cs[0]).number_format = "0.00"
        ws5.cell(r, 7, cs[1]).number_format = "0.00"
        ws5.cell(r, 8, fp["relative_shift_to_flip_pct"]).number_format = "+0.00;-0.00;0.00"
        c_d = ws5.cell(r, 9, vr["decision"])
        c_d.alignment = Alignment(horizontal="center", vertical="center")
        c_d.fill = deploy_fill if vr["decision"] == "DEPLOY" else hold_fill
        c_d.font = deploy_font if vr["decision"] == "DEPLOY" else hold_font
    _style_sheet(ws5, 4, 9, [20, 14, 15, 18, 18, 17, 17, 18, 13])

    # Comparative pipeline U_90 summary below row 10
    ws5.cell(10, 1, "Comparative Analytical Approaches (90% Upper Bound % and Rollout Call)").font = bold_font
    comp_headers = ["Analytical Approach", "Prairie-Wheat (%)", "Laurentian-Flood (%)", "Boreal-Timber (%)", "Coastal-Delta (%)", "Resulting Slate"]
    for c_i, h in enumerate(comp_headers, start=1):
        cell = ws5.cell(11, c_i, h)
        cell.fill = PatternFill("solid", fgColor="0F3D5E")
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    comp_rows = [
        ("Primary Forecast (Occupancy MLE + Pre-Fusion L1B AIPW + 3-Block Kruskal)", routes["golden"]),
        ("Raw Evaluated Baseline Only (No Occupancy Linkage)", routes["drop_S1"]),
        ("Drop Coarse-Key Collisions K_z >= 1 (Over-Correction)", routes["over_S1"]),
        ("Kitchen-Sink Telemetry AIPW (Includes Post-Fusion SNR & Cloud)", routes["drop_S2"]),
        ("Direct Observed-Tagger Chinchilla Scaling", routes["drop_S3"]),
        ("Standard 4-Rater Dawid-Skene EM on QA Panel", routes["one_fact_S3"]),
        ("Unadjusted Direct Read (Raw Eval + Unadjusted Shadow + Observed)", routes["direct"]),
        ("Standard Pipeline (Raw Eval + Kitchen-Sink AIPW + Dawid-Skene)", routes["rigorous"]),
    ]
    for r_off, (lbl, r_obj) in enumerate(comp_rows, start=12):
        ws5.cell(r_off, 1, lbl).alignment = Alignment(horizontal="left", vertical="center")
        ws5.cell(r_off, 2, r_obj["u90"]["Prairie-Wheat"]).number_format = "0.00"
        ws5.cell(r_off, 3, r_obj["u90"]["Laurentian-Flood"]).number_format = "0.00"
        ws5.cell(r_off, 4, r_obj["u90"]["Boreal-Timber"]).number_format = "0.00"
        ws5.cell(r_off, 5, r_obj["u90"]["Coastal-Delta"]).number_format = "0.00"
        ws5.cell(r_off, 6, r_obj["call"]).alignment = Alignment(horizontal="left", vertical="center")
    ws5.column_dimensions["F"].width = 48

    wb.save(str(out_path))
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Etienne Bouchard",
        last_by="Benoit Gagnon",
        created=XLSX_CREATED,
        modified=XLSX_MODIFIED,
        excel=True,
        company=ORG,
    )
    print(f"deliver.py built normalized workbook {out_path.name}")


def _add_slide_header(slide, title_text, subtitle_text, page_num, total_pages=6):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.11), Inches(12.2), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(21)
    p.font.bold = True
    p.font.color.rgb = WHITE

    sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.56), Inches(12.2), Inches(0.30))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = subtitle_text
    sp.font.name = "Calibri"
    sp.font.size = Pt(11.5)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.23), Inches(0.28))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = f"Alouette Geospatial AI Inc. | FY2027 GeoFormer-v5 Release Qualification Brief (As-Of 2026-12-08)   |   Slide {page_num} of {total_pages}"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED
    fp.alignment = PP_ALIGN.RIGHT


def _add_kpi_card(slide, left, top, width, height, label, value, sub, accent=TEAL):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = LIGHT_BG
    box.line.color.rgb = BORDER_RGB
    box.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.14), Inches(top + 0.14), Inches(width - 0.28), Inches(height - 0.20))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.name = "Calibri"
    p1.font.size = Pt(10.5)
    p1.font.bold = True
    p1.font.color.rgb = MUTED

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = "Calibri"
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = accent
    p2.space_before = Pt(3)

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(9.5)
    p3.font.color.rgb = SLATE
    p3.space_before = Pt(3)


def _add_table(slide, left, top, width, height, headers, rows, col_widths=None, font_size=10):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    for c_i, h in enumerate(headers):
        cell = tbl.cell(0, c_i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    for r_i, row in enumerate(rows, start=1):
        bg = WHITE if r_i % 2 == 1 else LIGHT_BG
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.color.rgb = SLATE
            if str(val) == "DEPLOY":
                p.font.bold = True
                p.font.color.rgb = GREEN
            elif str(val) == "HOLD":
                p.font.bold = True
                p.font.color.rgb = CRIMSON
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER


def _chart_u90_bounds(figures):
    verts = figures["verticals"]
    sens = figures["sensitivity"]
    labels = [r["vertical"] for r in verts]
    y_pos = np.arange(len(labels))

    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    for i, r in enumerate(verts):
        v = r["vertical"]
        col = "#15803D" if r["decision"] == "DEPLOY" else "#B91C1C"
        ss_lo, ss_hi = sens["single_step_u90_range"][v]
        ax.barh(i, r["fy2027_u90_pct"], height=0.48, color=col, alpha=0.82, label=("DEPLOY" if i == 1 else ("HOLD" if i == 0 else None)))
        ax.plot([ss_lo, ss_hi], [i, i], color="#0F172A", linewidth=2.6, marker="|", markersize=10, zorder=5)
        ax.scatter([r["fy2027_point_error_pct"]], [i], color="#FFFFFF", edgecolor="#0F172A", s=46, zorder=6)
        ax.plot([r["sla_ceiling_pct"], r["sla_ceiling_pct"]], [i - 0.34, i + 0.34], color="#0F3D5E", linewidth=2.5, linestyle="--", zorder=7)
        ax.text(max(r["fy2027_u90_pct"], r["sla_ceiling_pct"]) + 0.25, i, f"U90 {r['fy2027_u90_pct']:.2f}% vs {r['sla_ceiling_pct']:.2f}% ({r['decision']})", va="center", fontsize=9.2, fontweight="bold", color=col)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 12.2)
    ax.set_xlabel("FY2027 GeoFormer-v5 Segmentation Error Rate (%)", fontsize=10, fontweight="bold")
    ax.set_title("FY2027 90% Upper Predictive Bounds vs Contracted SLA Ceilings", fontsize=11.5, fontweight="bold", color="#0F3D5E")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    # Legend proxies
    from matplotlib.lines import Line2D
    handles = [
        Line2D([0], [0], color="#15803D", lw=7, label="U_90 <= Ceiling (DEPLOY)"),
        Line2D([0], [0], color="#B91C1C", lw=7, label="U_90 > Ceiling (HOLD)"),
        Line2D([0], [0], color="#0F3D5E", lw=2.2, ls="--", label="SLA Ceiling"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="w", markeredgecolor="#0F172A", markersize=7, label="Point Forecast E_2027"),
        Line2D([0], [0], color="#0F172A", lw=2.5, label="Single-Step Spec Range"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=8.3, frameon=True)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def _chart_step1_linkage(figures):
    verts = figures["verticals"]
    labels = [r["vertical"] for r in verts]
    x = np.arange(len(labels))
    w = 0.25
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    b1 = ax.bar(x - w, [r["e_base_raw"] * 100 for r in verts], w, label="Raw Evaluated Error (Leaked)", color="#94A3B8")
    b2 = ax.bar(x, [r["e_base"] * 100 for r in verts], w, label="Occupancy MLE (Unseen Baseline)", color="#0F3D5E")
    b3 = ax.bar(x + w, [r["e_base_drop_k"] * 100 for r in verts], w, label="Drop K_z >= 1 Collisions", color="#D97706")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 0.4, f"{h:.1f}%", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.set_ylabel("GeoFormer-v4 Baseline Error (%)", fontsize=10, fontweight="bold")
    ax.set_ylim(0, 30.0)
    ax.set_title("Raw Evaluation Understates Prairie-Wheat (-47%); Collision Deletion Overstates (+139%)", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax.legend(fontsize=8.5, loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def _chart_step2_attribution(figures):
    verts = figures["verticals"]
    labels = [r["vertical"] for r in verts]
    y = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    ax.axvline(1.0, color="#64748B", linestyle="--", linewidth=1.4, label="No Effect (rho = 1.00)")
    ax.scatter([r["rho_pipe"] for r in verts], y - 0.14, color="#0F3D5E", s=75, marker="o", label="Pre-Fusion L1B AIPW (Primary)", zorder=5)
    ax.scatter([r["rho_pipe_iv"] for r in verts], y - 0.02, color="#0E7490", s=65, marker="D", label="FPGA-Slot 2SLS IV", zorder=5)
    ax.scatter([r["rho_pipe_unadjusted"] for r in verts], y + 0.10, color="#D97706", s=65, marker="^", label="Unadjusted Shadow Ratio", zorder=4)
    ax.scatter([r["rho_pipe_ks_aipw"] for r in verts], y + 0.22, color="#B91C1C", s=75, marker="X", label="Kitchen-Sink Telemetry AIPW", zorder=4)
    for i, r in enumerate(verts):
        ax.text(r["rho_pipe"] - 0.02, i - 0.20, f"{r['rho_pipe']:.3f}", ha="right", fontsize=8.5, fontweight="bold", color="#0F3D5E")
        ax.text(r["rho_pipe_ks_aipw"] + 0.02, i + 0.22, f"{r['rho_pipe_ks_aipw']:.3f}", ha="left", fontsize=8.5, fontweight="bold", color="#B91C1C")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.5, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0.55, 1.44)
    ax.set_xlabel("SpecFuse-v2 Multiplicative Error Ratio (rho_pipe; < 1.0 = Error Reduction)", fontsize=9.5, fontweight="bold")
    ax.set_title("Post-Fusion Telemetry Control Inverts SpecFuse-v2 Sign; Pre-Fusion L1B Matches FPGA IV", fontsize=10.2, fontweight="bold", color="#0F3D5E")
    ax.legend(fontsize=8.2, loc="lower right")
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def _chart_step3_scaling(figures):
    verts = figures["verticals"]
    labels = [r["vertical"] for r in verts]
    x = np.arange(len(labels))
    w = 0.25
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.9))

    ax1.bar(x - w, [r["phi_scale_direct_obs"] for r in verts], w, label="Observed Tagger", color="#94A3B8")
    ax1.bar(x, [r["phi_scale"] for r in verts], w, label="3-Block Kruskal", color="#0F3D5E")
    ax1.bar(x + w, [r["phi_scale_dawid_skene"] for r in verts], w, label="4-Rater Dawid-Skene", color="#B91C1C")
    ax1.set_xticks(x)
    ax1.set_xticklabels([l.split("-")[0] for l in labels], fontsize=9, fontweight="bold")
    ax1.set_ylabel("12B / 1.8B Error Ratio (phi_scale)", fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0.45, 1.02)
    ax1.set_title("Scaling Ratio by Estimator", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax1.legend(fontsize=7.8, loc="lower left")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.bar(x - 0.18, [r["g2_kruskal_20df"] for r in verts], 0.34, label="3-Block Kruskal (20 df)", color="#0E7490")
    ax2.bar(x + 0.18, [r["g2_dawid_skene_30df"] for r in verts], 0.34, label="4-Rater Dawid-Skene (30 df)", color="#B91C1C")
    ax2.set_yscale("log")
    ax2.set_xticks(x)
    ax2.set_xticklabels([l.split("-")[0] for l in labels], fontsize=9, fontweight="bold")
    ax2.set_ylabel("Contingency Deviance G^2 (log scale)", fontsize=9.5, fontweight="bold")
    ax2.set_title("4-Rater Panel Goodness-of-Fit", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax2.legend(fontsize=7.8, loc="upper left")
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def build_deck(figures, out_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    verts = figures["verticals"]
    sens = figures["sensitivity"]
    ps = figures["panel_stats"]

    # Slide 1: Rollout Decision
    sl1 = prs.slides.add_slide(blank)
    _add_slide_header(
        sl1,
        "DEPLOY GeoFormer-v5 for Laurentian-Flood and Coastal-Delta; HOLD Prairie-Wheat and Boreal-Timber",
        "FY2027 production rollout qualification (12.0B / 96.0B vs v4 1.8B / 16.0B) under Release Standard ALOUETTE-REL-2027-01",
        1,
    )
    for i, vr in enumerate(verts):
        acc = GREEN if vr["decision"] == "DEPLOY" else CRIMSON
        _add_kpi_card(
            sl1, 0.55 + i * 3.12, 1.20, 2.92, 1.48,
            f"{vr['vertical']} (Ceiling {vr['sla_ceiling_pct']:.2f}%)",
            f"{vr['decision']} ({vr['fy2027_u90_pct']:.2f}%)",
            f"Point {vr['fy2027_point_error_pct']:.2f}% | Headroom {vr['ceiling_headroom_pp']:+.2f} pp",
            accent=acc,
        )
    rows1 = [
        [
            r["vertical"], f"{r['sla_ceiling_pct']:.2f}%", f"{r['e_base']:.4f}",
            f"{r['rho_pipe']:.4f}", f"{r['phi_scale']:.4f}", f"{r['fy2027_point_error_pct']:.2f}%",
            f"{r['total_se_log']:.4f}", f"{r['fy2027_u90_pct']:.2f}%", r["decision"],
        ]
        for r in verts
    ]
    _add_table(
        sl1, 0.55, 2.96, 12.23, 2.55,
        ["Vertical", "SLA Ceiling", "e_base", "rho_pipe", "phi_scale", "E_2027", "SE_log", "U_90", "Decision"],
        rows1, col_widths=[2.2, 1.25, 1.2, 1.2, 1.2, 1.2, 1.15, 1.25, 1.58], font_size=10.5,
    )
    tb1 = sl1.shapes.add_textbox(Inches(0.55), Inches(5.72), Inches(12.23), Inches(1.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = (
        "Key finding: Laurentian-Flood (5.70% vs 6.20% ceiling) and Coastal-Delta (6.17% vs 6.85% ceiling) clear contracted FY2027 SLA ceilings "
        "with full estimation uncertainty propagated, whereas Prairie-Wheat (7.95% vs 5.40%) and Boreal-Timber (8.77% vs 7.50%) exceed ceilings "
        "and remain on GeoFormer-v4. Unadjusted or post-fusion pipelines invert every vertical on the slate."
    )
    p1.font.name = "Calibri"
    p1.font.size = Pt(11.5)
    p1.font.color.rgb = SLATE

    # Slide 2: Forecast Bounds & Sensitivity Envelope
    sl2 = prs.slides.add_slide(blank)
    _add_slide_header(
        sl2,
        "Every Valid Estimation Variant Keeps All Four Verticals Strictly on the Same Side of SLA Ceilings",
        "Point forecast E_2027, log-normal 90% predictive upper bound U_90, and single-step sensitivity intervals",
        2,
    )
    sl2.shapes.add_picture(io.BytesIO(_chart_u90_bounds(figures)), Inches(0.45), Inches(1.18), width=Inches(8.1))
    tb2 = sl2.shapes.add_textbox(Inches(8.75), Inches(1.30), Inches(4.05), Inches(5.3))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    for idx_b, txt in enumerate([
        "Decision Stability & Headroom",
        f"- Laurentian-Flood: U_90 = 5.70% (single-step range {sens['single_step_u90_range']['Laurentian-Flood'][0]:.2f}% to {sens['single_step_u90_range']['Laurentian-Flood'][1]:.2f}%), staying strictly below 6.20% ceiling.",
        f"- Coastal-Delta: U_90 = 6.17% (single-step range {sens['single_step_u90_range']['Coastal-Delta'][0]:.2f}% to {sens['single_step_u90_range']['Coastal-Delta'][1]:.2f}%), staying strictly below 6.85% ceiling.",
        f"- Prairie-Wheat: U_90 = 7.95% (range {sens['single_step_u90_range']['Prairie-Wheat'][0]:.2f}% to {sens['single_step_u90_range']['Prairie-Wheat'][1]:.2f}%), exceeding 5.40% ceiling by +2.55 pp.",
        f"- Boreal-Timber: U_90 = 8.77% (range {sens['single_step_u90_range']['Boreal-Timber'][0]:.2f}% to {sens['single_step_u90_range']['Boreal-Timber'][1]:.2f}%), exceeding 7.50% ceiling by +1.27 pp.",
        "- Linear first-order delta bounds agree on all four deployment calls.",
    ]):
        p = tf2.paragraphs[0] if idx_b == 0 else tf2.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(13 if idx_b == 0 else 10.8)
        p.font.bold = (idx_b == 0)
        p.font.color.rgb = NAVY if idx_b == 0 else SLATE
        p.space_after = Pt(8)

    # Slide 3: Step 1 Occupancy-Deconvolved Entity Linkage
    sl3 = prs.slides.add_slide(blank)
    _add_slide_header(
        sl3,
        "Swath-to-Cadastral Occupancy Deconvolution Recovers Unseen-Parcel GeoFormer-v4 Baseline Error",
        "Raw parcel scores understate Prairie-Wheat by 47%; deleting coarse-key collisions wipes out dense uniform strata (+139%)",
        3,
    )
    sl3.shapes.add_picture(io.BytesIO(_chart_step1_linkage(figures)), Inches(0.45), Inches(1.22), width=Inches(8.0))
    tb3 = sl3.shapes.add_textbox(Inches(8.65), Inches(1.28), Inches(4.15), Inches(5.3))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    for idx_b, txt in enumerate([
        "Entity-Linkage Findings",
        f"- Deduplicated {ps['raw_swath_rows']:,} ingest pulls ({ps['superseded_swath_rows']:,} superseded, {ps['aborted_swath_rows']:,} cloud-aborted excluded) into {ps['total_committed_hits']:,} committed swath hits across {ps['cadastral_strata']:,} amalgamated cadastral strata.",
        f"- Within K_z >= 1 strata on Prairie-Wheat, empirical error drops sharply from {figures['diagnostics']['s1_prairie_low_pov_err']:.4f} (p_ov < 0.15) to {figures['diagnostics']['s1_prairie_hi_pov_err']:.4f} (p_ov >= 0.55).",
        f"- Exact binomial occupancy logit MLE recovers Prairie-Wheat 0.1072, Boreal-Timber 0.1113, Coastal-Delta 0.1173, and Laurentian-Flood 0.1204.",
        "- Ignoring overlap flips Prairie-Wheat to 4.18% (false DEPLOY); dropping K_z >= 1 flips every vertical to HOLD.",
    ]):
        p = tf3.paragraphs[0] if idx_b == 0 else tf3.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(13 if idx_b == 0 else 10.6)
        p.font.bold = (idx_b == 0)
        p.font.color.rgb = NAVY if idx_b == 0 else SLATE
        p.space_after = Pt(8)

    # Slide 4: Step 2 Causal SpecFuse-v2 Attribution
    sl4 = prs.slides.add_slide(blank)
    _add_slide_header(
        sl4,
        "Pre-Fusion L1B Radiometry Proves SpecFuse-v2 Cuts Errors 14%-32%; Post-Fusion Telemetry Inverts Sign",
        "Post-execution SNR and cloud telemetry inflate R^2 to 0.902 while inducing strong Berkson collider bias (r = -0.466)",
        4,
    )
    sl4.shapes.add_picture(io.BytesIO(_chart_step2_attribution(figures)), Inches(0.45), Inches(1.22), width=Inches(8.0))
    tb4 = sl4.shapes.add_textbox(Inches(8.65), Inches(1.28), Inches(4.15), Inches(5.3))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    for idx_b, txt in enumerate([
        "Causal Attribution Diagnostics",
        f"- Across all {ps['active_shadow_scenes']:,} paired scenes, downlink_utc precedes telemetry_write_utc by {ps['min_stage_lag_min']:.1f} to {ps['max_stage_lag_min']:.1f} minutes, proving telemetry SNR and cloud columns are post-treatment outcomes.",
        f"- Conditioning on post-fusion telemetry yields negative treatment-to-pre-fusion-SNR correlation (r = {figures['diagnostics']['s2_laurentian_berkson_corr']:+.3f} on Laurentian-Flood) and flips rho_pipe to 1.2988 (false HOLD).",
        f"- Pre-fusion L1B AIPW recovers Laurentian-Flood 0.6790 (FPGA-slot 2SLS IV: {figures['diagnostics']['s2_laurentian_iv_rho']:.4f}), Coastal-Delta 0.7217, Boreal-Timber 0.8334, and Prairie-Wheat 0.8557.",
        "- Unadjusted ratios (0.8457) and no-L1B models (0.8235) remain severely confounded by synoptic cloud routing.",
    ]):
        p = tf4.paragraphs[0] if idx_b == 0 else tf4.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(13 if idx_b == 0 else 10.6)
        p.font.bold = (idx_b == 0)
        p.font.color.rgb = NAVY if idx_b == 0 else SLATE
        p.space_after = Pt(8)

    # Slide 5: Step 3 3-Block Kruskal Scaling Inversion
    sl5 = prs.slides.add_slide(blank)
    _add_slide_header(
        sl5,
        "Cross-Modality 3-Block Kruskal Deconvolution Removes Optical-Cirrus Tagger Bias on Scaling",
        "4-rater conditional-independence Dawid-Skene fails G^2 goodness-of-fit massively on Boreal-Timber (1,158.2 vs 17.8)",
        5,
    )
    sl5.shapes.add_picture(io.BytesIO(_chart_step3_scaling(figures)), Inches(0.45), Inches(1.25), width=Inches(8.6))
    tb5 = sl5.shapes.add_textbox(Inches(9.20), Inches(1.28), Inches(3.65), Inches(5.3))
    tf5 = tb5.text_frame
    tf5.word_wrap = True
    for idx_b, txt in enumerate([
        "Scaling & Rater Panel Findings",
        f"- Boreal-Timber 4-rater panel rejects conditional independence at G^2 = {figures['diagnostics']['s3_boreal_g2_ds']:,.1f} (30 df) vs {figures['diagnostics']['s3_boreal_g2_kruskal']:.1f} (20 df) under 3-block Kruskal MLE.",
        f"- Shared optical-cirrus errors mask Boreal-Timber's floor: v4 true error is 0.2525 (vs 0.0874 observed, 0.0729 Dawid-Skene) and 12B/1.8B phi = 0.9043 (vs 0.7016 observed, 0.6578 Dawid-Skene).",
        "- On Prairie-Wheat, v4 true error is 0.1863 (G^2 = 13.9 vs 580.2 Dawid-Skene).",
        "- Opposite regime on Laurentian-Flood: clear-sky tagger noise overstates raw phi (0.8694 vs 0.6379 true).",
    ]):
        p = tf5.paragraphs[0] if idx_b == 0 else tf5.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(12.5 if idx_b == 0 else 10.3)
        p.font.bold = (idx_b == 0)
        p.font.color.rgb = NAVY if idx_b == 0 else SLATE
        p.space_after = Pt(7)

    # Slide 6: Flip Thresholds & Rollout Governance
    sl6 = prs.slides.add_slide(blank)
    _add_slide_header(
        sl6,
        "Rollout Slate Holds Across All Valid Specifications with Clear Margins to Every SLA Flip Point",
        "Estimation-uncertainty sensitivity ranges, ceiling flip thresholds, and FY2027 engineering actions",
        6,
    )
    rows6 = []
    for r in verts:
        v = r["vertical"]
        ss = sens["single_step_u90_range"][v]
        cs = sens["full_sample_u90_range"][v]
        fp = sens["flip_points"][v]
        rows6.append([
            v, f"{r['sla_ceiling_pct']:.2f}%", f"{r['fy2027_u90_pct']:.2f}%",
            f"{ss[0]:.2f}% - {ss[1]:.2f}%", f"{cs[0]:.2f}% - {cs[1]:.2f}%",
            f"{fp['relative_shift_to_flip_pct']:+.1f}%", r["decision"],
        ])
    _add_table(
        sl6, 0.55, 1.25, 12.23, 2.55,
        ["Vertical", "Ceiling", "Primary U_90", "Single-Step Range", "Joint Spec Range", "Shift to Flip", "Decision"],
        rows6, col_widths=[2.2, 1.2, 1.35, 2.05, 2.05, 1.55, 1.83], font_size=10.5,
    )
    tb6 = sl6.shapes.add_textbox(Inches(0.55), Inches(4.10), Inches(12.23), Inches(2.75))
    tf6 = tb6.text_frame
    tf6.word_wrap = True
    for idx_b, txt in enumerate([
        "FY2027 Rollout Actions & Operational Governance",
        "- DEPLOY Laurentian-Flood (U_90 5.70% <= 6.20%; +8.8% adverse shift required to flip) and Coastal-Delta (U_90 6.17% <= 6.85%; +11.0% shift to flip) onto GeoFormer-v5 with full SpecFuse-v2 acceleration.",
        "- HOLD Prairie-Wheat (U_90 7.95% > 5.40%; requires -32.0% error reduction) and Boreal-Timber (U_90 8.77% > 7.50%; requires -14.5% reduction) on incumbent GeoFormer-v4 while addressing unseen-parcel generalization and optical-cirrus robustness.",
        f"- Cross-table operational consistency confirmed: monthly swath ingests and shadow telemetry track Canadian seasonal imaging cycles cleanly (r = {ps['r_swath_shadow_20m']:+.4f}); cluster power/PUE and antenna maintenance logs sit outside SLA qualification.",
    ]):
        p = tf6.paragraphs[0] if idx_b == 0 else tf6.add_paragraph()
        p.text = txt
        p.font.name = "Calibri"
        p.font.size = Pt(13 if idx_b == 0 else 11.0)
        p.font.bold = (idx_b == 0)
        p.font.color.rgb = NAVY if idx_b == 0 else SLATE
        p.space_after = Pt(8)

    prs.save(str(out_path))
    postprocess.normalize_pptx(
        str(out_path),
        creator="Benoit Gagnon",
        last_by="Chantal Ouellet",
        created=PPTX_CREATED,
        modified=PPTX_MODIFIED,
        title="FY2027 GeoFormer-v5 Production Rollout Qualification Brief",
        company=ORG,
    )
    print(f"deliver.py built normalized deck {out_path.name}")


def build_deliverables_and_zips(figures, target_dir=None, out_dir=None):
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    tdir = Path(target_dir) if target_dir is not None else (odir / "target")
    gdir = odir / "golden"
    gdir.mkdir(parents=True, exist_ok=True)

    xlsx_path = gdir / "alouette_fy2027_scaling_forecast.xlsx"
    pptx_path = gdir / "alouette_fy2027_deployment_brief.pptx"

    build_workbook(figures, xlsx_path)
    build_deck(figures, pptx_path)

    postprocess.own_mtimes(str(tdir), TARGET_STAMPS)
    postprocess.own_mtimes(str(gdir), {
        xlsx_path.name: XLSX_STAMP,
        pptx_path.name: PPTX_STAMP,
    })

    tzip = odir / "target.zip"
    gzip = odir / "golden.zip"
    postprocess.zip_folder(str(tdir), str(tzip))
    postprocess.zip_folder(str(gdir), str(gzip))
    print(f"deliver.py cut {tzip.name} ({tzip.stat().st_size:,} bytes) and {gzip.name} ({gzip.stat().st_size:,} bytes)")
    return xlsx_path, pptx_path, tzip, gzip


if __name__ == "__main__":
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    build_deliverables_and_zips(figs)
