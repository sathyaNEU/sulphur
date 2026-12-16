#!/usr/bin/env python3
"""
deliver.py -- Builds the two golden deliverables for task4 (Architecture 18):
  1. yarra_2027_meridian9_mandate.json
  2. yarra_2027_meridian9_forecast.xlsx (authentic analyst tabs, live Excel
     formulas with injected cached values, postprocessed via postprocess.py)
and cuts task4/golden.zip with distinct post-as_of timestamps.
"""
import datetime as dt
import json
import os
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import postprocess

GOLDEN_TIMESTAMPS = {
    "yarra_2027_meridian9_forecast.xlsx": dt.datetime(2027, 1, 3, 4, 38, 15, tzinfo=dt.timezone.utc),
    "yarra_2027_meridian9_mandate.json": dt.datetime(2027, 1, 3, 5, 12, 41, tzinfo=dt.timezone.utc),
}


def _inject_cached_values(xlsx_path, cache_map):
    """Inject cached <v> values into formula cells in sheet XMLs so readers
    without Excel recalculation see exact evaluated figures while formulas remain live."""
    ns_main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    ET.register_namespace("", ns_main)
    wb_tmp = openpyxl.load_workbook(str(xlsx_path), data_only=False)
    sheet_names = wb_tmp.sheetnames
    wb_tmp.close()

    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = {n: zin.read(n) for n in zin.namelist()}

    for idx, sname in enumerate(sheet_names, 1):
        if sname not in cache_map:
            continue
        xml_key = f"xl/worksheets/sheet{idx}.xml"
        if xml_key not in items:
            continue
        root = ET.fromstring(items[xml_key])
        cmap = cache_map[sname]
        for c_el in root.iter(f"{{{ns_main}}}c"):
            ref = c_el.attrib.get("r")
            if ref in cmap:
                val = cmap[ref]
                v_el = c_el.find(f"{{{ns_main}}}v")
                if v_el is None:
                    v_el = ET.SubElement(c_el, f"{{{ns_main}}}v")
                if isinstance(val, str):
                    c_el.attrib["t"] = "str"
                    v_el.text = val
                else:
                    if "t" in c_el.attrib:
                        del c_el.attrib["t"]
                    v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
        items[xml_key] = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    with zipfile.ZipFile(xlsx_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for k, v in items.items():
            zout.writestr(k, v)


def write_mandate_json(golden_dir, figs):
    m = figs["mandate"]
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    tr = figs["tracks"]

    payload = {
        "organization": "Yarra Predictive Systems Pty Ltd",
        "jurisdiction": "Melbourne, Victoria, Australia",
        "currency": "AUD",
        "platform": "MERIDIAN-9",
        "policy_reference": "SAP-2027-R1",
        "schedule_authority": "deployment_tracks_2027.xlsx (Ratified_Nov2026)",
        "as_of_date": figs["as_of"],
        "rollout_determination": {
            "status": m["rollout_status"],
            "compute_posture_code": m["compute_posture_code"],
            "compute_posture": m["compute_posture"],
            "reserve_tier_code": m["reserve_tier_code"],
            "reserve_tier": m["reserve_tier"],
            "funded_reserve_aud_m": m["funded_reserve_aud_m"],
            "summary_statement": (
                "Authorize the January 2027 MERIDIAN-9 settlement screening rollout on the Burst-Elastic Compute "
                "posture with the Tier-2 Elevated SLA Reserve (AUD 7.5M), rejecting Standard Compute, Dedicated-Peak "
                "Compute, Tier-1 Standard Reserve (AUD 5.0M), and Tier-3 Containment / Hold."
            ),
        },
        "operating_axes": {
            "compute_peak_factor": {
                "value": s1["kappa_sync"],
                "unrounded": s1["kappa_sync_exact"],
                "ratified_band": f"[{tr['compute_lines'][0]:.2f}, {tr['compute_lines'][1]:.2f})",
                "classification": m["compute_posture"],
            },
            "annual_sla_loss_exposure_aud_m": {
                "value": m["annual_sla_exposure_m"],
                "unrounded": m["annual_sla_exposure_m_exact"],
                "unit_penalty_aud_m": tr["unit_penalty_m"],
                "ratified_band": f"[AUD {tr['reserve_lines'][0]:.2f}M, AUD {tr['reserve_lines'][1]:.2f}M)",
                "classification": m["reserve_tier"],
            },
        },
        "primary_2027_forecasts": {
            "synchronized_peak_compute_cu": {
                "estimate": s1["sync_peak_cu"],
                "unrounded": s1["sync_peak_cu_exact"],
                "band": s1["sync_peak_cu_band"],
                "historical_mean_active_cu": s1["obs_mean_active_cu"],
            },
            "compute_peak_factor_kappa_sync": {
                "estimate": s1["kappa_sync"],
                "unrounded": s1["kappa_sync_exact"],
                "band": s1["kappa_sync_band"],
            },
            "unified_9_model_top10_capture_c9": {
                "estimate": s2["c9_capture"],
                "unrounded": s2["c9_capture_exact"],
                "band": s2["c9_capture_band"],
            },
            "unified_9_model_brier_skill_bss9": {
                "estimate": s2["bss9_skill"],
                "unrounded": s2["bss9_skill_exact"],
                "band": s2["bss9_skill_band"],
            },
            "expected_2027_sla_breach_batches": {
                "estimate": s3["expected_breaches"],
                "unrounded": s3["expected_breaches_exact"],
                "band": s3["expected_breaches_band"],
                "scheduled_batches": figs["counts"]["step3"]["scheduled_2027_batches"],
                "breach_cutoff_exceptions": tr["breach_cut"],
            },
            "expected_2027_excess_exceptions": {
                "estimate": s3["expected_excess"],
                "unrounded": s3["expected_excess_exact"],
                "band": s3["expected_excess_band"],
            },
        },
        "empirical_diagnostics": {
            "step1_noise_floor_diff_cu": s1["sigma_diff_floor_cu"],
            "step1_warped_fpca_resid_sd_cu": s1["sigma_golden_cu"],
            "step1_ll_gain_over_single_template_nats": s1["ll_gain_vs_1tpl"],
            "step2_triple_emp_optimal_brier": s2["brier_closure"]["emp_opt_brier"],
            "step2_triple_pred_optimal_brier": s2["brier_closure"]["pred_opt_brier"],
            "step2_triple_linear_pool_brier": s2["brier_closure"]["lin_brier"],
            "step2_triple_naive_bayes_brier": s2["brier_closure"]["nb_brier"],
            "step3_hllp_ll_gain_vs_batch_glmm_nats": s3["ll_gain_vs_glmm"],
            "step3_hllp_ll_gain_vs_14feat_glmm_nats": s3["ll_gain_vs_14feat"],
            "step3_hllp_ll_gain_vs_plain_llp_nats": s3["ll_gain_vs_plain_llp"],
        },
        "conformed_archive_counts": figs["counts"],
        "rejected_alternatives": [
            {
                "posture": "Standard Compute + Tier-3 Containment / Hold",
                "exposure_aud_m": figs["routes"]["reflex"]["exposure_m"],
                "kappa_sync": figs["routes"]["reflex"]["kappa"],
                "rejection_basis": "Cross-sectional averaging smears warped runs (resid SD 72.52 vs 27.12 CU floor); linear probability pooling under-extremizes 3-model Brier (0.07295 vs 0.06762); Batch-Mean GLMM loses 30.9 nats on historical batches.",
            },
            {
                "posture": "Dedicated-Peak Compute + Tier-3 Containment / Hold",
                "exposure_aud_m": figs["routes"]["rigorous"]["exposure_m"],
                "kappa_sync": figs["routes"]["rigorous"]["kappa"],
                "rejection_basis": "Per-curve GCV-spline / 1-template peak stacking loses 22,786 nats vs joint amplitude-phase registration; accuracy-weighted probit ignores 6+3 correlation redundancy; 14-feature GLMM loses 23.4 nats on historical batches.",
            },
            {
                "posture": "Tier-1 Standard Reserve (AUD 5.0M)",
                "exposure_aud_m": figs["routes"]["s3_over_plain_llp"]["exposure_m"],
                "kappa_sync": s1["kappa_sync"],
                "rejection_basis": "Independent Naive Bayes degrades 3-model Brier to 0.08562; Plain LLP (tau = 0) omits batch dispersion and loses 970.2 nats on historical batches.",
            },
        ],
    }

    out_path = Path(golden_dir) / "yarra_2027_meridian9_mandate.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out_path


def write_forecast_xlsx(golden_dir, figs):
    wb = openpyxl.Workbook()
    m = figs["mandate"]
    s1, s2, s3 = figs["step1"], figs["step2"], figs["step3"]
    tr = figs["tracks"]

    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    hi_fill = PatternFill("solid", fgColor="DBEAFE")
    alt_fill = PatternFill("solid", fgColor="F8FAFC")
    white_bold = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    title_f = Font(name="Calibri", size=13, bold=True, color="1B365D")
    sec_f = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    bold_f = Font(name="Calibri", size=10, bold=True, color="1E293B")
    reg_f = Font(name="Calibri", size=10, color="1E293B")
    note_f = Font(name="Calibri", size=9, italic=True, color="475569")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    cache = {}

    def style_hdr(ws, row, ncols, fill=navy_fill, font=white_bold):
        for c in range(1, ncols + 1):
            cell = ws.cell(row, c)
            cell.fill = fill
            cell.font = font
            cell.border = bdr
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    def style_row(ws, row, ncols, fill=None, bold=False):
        for c in range(1, ncols + 1):
            cell = ws.cell(row, c)
            cell.font = bold_f if bold else reg_f
            cell.border = bdr
            if fill:
                cell.fill = fill

    # ==================== TAB 1: Executive_Mandate ====================
    ws1 = wb.active
    ws1.title = "Executive_Mandate"
    ws1["A1"] = "Yarra Predictive Systems Pty Ltd | 2027 MERIDIAN-9 Rollout Determination (SAP-2027)"
    ws1["A1"].font = title_f
    ws1["A2"] = "Valuation As-Of: 31 December 2026 | Authority: Policy SAP-2027-R1 & Ratified_Nov2026 | Prepared for External Risk Assurance"
    ws1["A2"].font = note_f

    ws1["A4"] = "Committed Determination:"
    ws1["A4"].font = sec_f
    ws1["B4"] = (
        "Authorize the January 2027 MERIDIAN-9 settlement screening rollout on the Burst-Elastic Compute posture "
        "with the Tier-2 Elevated SLA Reserve (AUD 7.5M), rejecting Standard Compute, Dedicated-Peak Compute, "
        "Tier-1 Standard Reserve (AUD 5.0M), and Tier-3 Containment / Hold."
    )
    ws1["B4"].font = bold_f
    ws1["B4"].fill = hi_fill
    ws1.merge_cells("B4:F4")
    ws1.row_dimensions[4].height = 30
    ws1["B4"].alignment = Alignment(wrap_text=True, vertical="center")

    ws1["A6"] = "Operating Axis Evaluation (Live Formulas Linked to Component Sheets and Ratified_Nov2026)"
    ws1["A6"].font = sec_f
    headers1 = ["Operating Axis", "Point Estimate", "Units", "Ratified Lower", "Ratified Upper", "Classification / Mandate"]
    for idx, h in enumerate(headers1, 1):
        ws1.cell(7, idx, h)
    style_hdr(ws1, 7, 6)

    ws1.cell(8, 1, "Compute Peak Factor (kappa_sync)")
    ws1.cell(8, 2, "=Compute_Registration!B8")
    ws1.cell(8, 2).number_format = "0.000"
    ws1.cell(8, 3, "Ratio (P_sync / P_bar_hist)")
    ws1.cell(8, 4, "=Policy_Tracks_Inputs!C5")
    ws1.cell(8, 4).number_format = "0.00"
    ws1.cell(8, 5, "=Policy_Tracks_Inputs!D5")
    ws1.cell(8, 5).number_format = "0.00"
    ws1.cell(8, 6, '=IF(B8<D8,"Standard Compute",IF(B8<E8,"Burst-Elastic Compute","Dedicated-Peak Compute"))')
    style_row(ws1, 8, 6, fill=hi_fill, bold=True)

    ws1.cell(9, 1, "Annual SLA Loss Exposure")
    ws1.cell(9, 2, "=(1-Ensemble_Covariance!B8)*Batch_SLA_Forecast!B8*Policy_Tracks_Inputs!B14")
    ws1.cell(9, 2).number_format = "0.000"
    ws1.cell(9, 3, "AUD Millions")
    ws1.cell(9, 4, "=Policy_Tracks_Inputs!C10")
    ws1.cell(9, 4).number_format = "0.00"
    ws1.cell(9, 5, "=Policy_Tracks_Inputs!D10")
    ws1.cell(9, 5).number_format = "0.00"
    ws1.cell(9, 6, '=IF(B9<D9,"Tier-1 Standard Reserve (AUD 5.0M)",IF(B9<E9,"Tier-2 Elevated SLA Reserve (AUD 7.5M)","Tier-3 Containment / Hold"))')
    style_row(ws1, 9, 6, fill=hi_fill, bold=True)

    ws1.cell(10, 1, "Rollout Authorization Verdict")
    ws1.cell(10, 2, '=IF(B9<E9,"AUTHORIZED","HELD_IN_CONTAINMENT")')
    ws1.cell(10, 3, "SAP-2027 Section 4.3")
    ws1.cell(10, 4, "=Policy_Tracks_Inputs!E10")
    ws1.cell(10, 4).number_format = "0.00"
    ws1.cell(10, 5, "AUD Millions Funded Reserve")
    ws1.cell(10, 6, '=B10&" | "&F8&" | "&F9')
    style_row(ws1, 10, 6, fill=alt_fill, bold=True)

    cache["Executive_Mandate"] = {
        "B8": s1["kappa_sync_exact"],
        "D8": tr["compute_lines"][0],
        "E8": tr["compute_lines"][1],
        "F8": m["compute_posture"],
        "B9": m["annual_sla_exposure_m_exact"],
        "D9": tr["reserve_lines"][0],
        "E9": tr["reserve_lines"][1],
        "F9": "Tier-2 Elevated SLA Reserve (AUD 7.5M)",
        "B10": m["rollout_status"],
        "D10": tr["tier2_fund_m"],
        "F10": f"{m['rollout_status']} | {m['compute_posture']} | Tier-2 Elevated SLA Reserve (AUD 7.5M)",
    }

    ws1["A12"] = "Six Primary 2027 Statistical Forecasts (Independent Estimation Pillars)"
    ws1["A12"].font = sec_f
    for idx, h in enumerate(["Forecast Quantity", "Primary Estimate", "Lower Band", "Upper Band", "Units", "Supporting Sheet"], 1):
        ws1.cell(13, idx, h)
    style_hdr(ws1, 13, 6)

    f_rows = [
        ("Synchronized Peak Compute Load (P_sync)", "=Compute_Registration!B7", s1["sync_peak_cu_band"][0], s1["sync_peak_cu_band"][1], "CU", "Compute_Registration", "0.0", s1["sync_peak_cu_exact"]),
        ("Compute Peak Factor (kappa_sync)", "=Compute_Registration!B8", s1["kappa_sync_band"][0], s1["kappa_sync_band"][1], "Ratio", "Compute_Registration", "0.000", s1["kappa_sync_exact"]),
        ("Unified 9-Model Top-10% Capture (C_9)", "=Ensemble_Covariance!B8", s2["c9_capture_band"][0], s2["c9_capture_band"][1], "Proportion", "Ensemble_Covariance", "0.0000", s2["c9_capture_exact"]),
        ("Unified 9-Model Brier Skill Score (BSS_9)", "=Ensemble_Covariance!B9", s2["bss9_skill_band"][0], s2["bss9_skill_band"][1], "Skill Score", "Ensemble_Covariance", "0.0000", s2["bss9_skill_exact"]),
        ("Expected 2027 Stress-Batch SLA Breaches", "=Batch_SLA_Forecast!B8", s3["expected_breaches_band"][0], s3["expected_breaches_band"][1], "Batches (of 200)", "Batch_SLA_Forecast", "0.00", s3["expected_breaches_exact"]),
        ("Expected 2027 Excess Exceptions (>44/batch)", "=Batch_SLA_Forecast!B9", s3["expected_excess_band"][0], s3["expected_excess_band"][1], "Exceptions", "Batch_SLA_Forecast", "0.0", s3["expected_excess_exact"]),
    ]
    for r_i, (nm, fml, lo, hi, unit, sh, numfmt, cval) in enumerate(f_rows, 14):
        ws1.cell(r_i, 1, nm)
        ws1.cell(r_i, 2, fml).number_format = numfmt
        ws1.cell(r_i, 3, lo).number_format = numfmt
        ws1.cell(r_i, 4, hi).number_format = numfmt
        ws1.cell(r_i, 5, unit)
        ws1.cell(r_i, 6, sh)
        style_row(ws1, r_i, 6, fill=alt_fill if r_i % 2 == 0 else None)
        cache["Executive_Mandate"][f"B{r_i}"] = cval

    ws1["A21"] = "Decision Comparison Across Standard Analytical Shortcuts"
    ws1["A21"].font = sec_f
    for idx, h in enumerate(["Analytical Route", "kappa_sync", "C_9", "E[N_breach]", "Exposure (AUD M)", "Implied Mandate"], 1):
        ws1.cell(22, idx, h)
    style_hdr(ws1, 22, 6)
    rt_rows = [
        ("Adopted MERIDIAN-9 Specification", "=B8", "=Ensemble_Covariance!B8", "=Batch_SLA_Forecast!B8", "=B9", "=F10", s1["kappa_sync_exact"], s2["c9_capture_exact"], s3["expected_breaches_exact"], m["annual_sla_exposure_m_exact"], cache["Executive_Mandate"]["F10"]),
        ("Cross-sectional mean + Linear pool + Batch-Mean GLMM", s1["rivals"]["agg_mean"]["kappa"], s2["rivals"]["linear_pool"]["c9"], s3["rivals"]["batch_glmm"]["breaches"], "=(1-C24)*D24*Policy_Tracks_Inputs!$B$14", figs["routes"]["reflex"]["call"], None, None, None, figs["routes"]["reflex"]["exposure_m"], None),
        ("GCV-spline max + Accuracy-wt probit + 14-feat GLMM", s1["rivals"]["spline_max"]["kappa"], s2["rivals"]["acc_wt_probit"]["c9"], s3["rivals"]["batch_14feat_glmm"]["breaches"], "=(1-C25)*D25*Policy_Tracks_Inputs!$B$14", figs["routes"]["rigorous"]["call"], None, None, None, figs["routes"]["rigorous"]["exposure_m"], None),
        ("1-Template Elastic EM + Naive Bayes + Plain LLP (tau=0)", s1["rivals"]["one_tpl_em"]["kappa"], s2["rivals"]["naive_bayes_indep"]["c9"], s3["rivals"]["plain_llp_tau0"]["breaches"], "=(1-C26)*D26*Policy_Tracks_Inputs!$B$14", "AUTHORIZED | Dedicated-Peak Compute | Tier-1 Standard Reserve", None, None, None, round((1.0 - s2["rivals"]["naive_bayes_indep"]["c9"]) * s3["rivals"]["plain_llp_tau0"]["breaches"] * tr["unit_penalty_m"], 2), None),
    ]
    for r_i, row in enumerate(rt_rows, 23):
        ws1.cell(r_i, 1, row[0])
        ws1.cell(r_i, 2, row[1]).number_format = "0.000"
        ws1.cell(r_i, 3, row[2]).number_format = "0.0000"
        ws1.cell(r_i, 4, row[3]).number_format = "0.00"
        ws1.cell(r_i, 5, row[4]).number_format = "0.00"
        ws1.cell(r_i, 6, row[5])
        style_row(ws1, r_i, 6, fill=hi_fill if r_i == 23 else None, bold=(r_i == 23))
        if row[6] is not None:
            cache["Executive_Mandate"][f"B{r_i}"] = row[6]
            cache["Executive_Mandate"][f"C{r_i}"] = row[7]
            cache["Executive_Mandate"][f"D{r_i}"] = row[8]
            cache["Executive_Mandate"][f"E{r_i}"] = row[9]
            cache["Executive_Mandate"][f"F{r_i}"] = row[10]
        else:
            cache["Executive_Mandate"][f"E{r_i}"] = row[9]

    for col, w in [("A", 44), ("B", 18), ("C", 26), ("D", 16), ("E", 24), ("F", 54)]:
        ws1.column_dimensions[col].width = w
    ws1.freeze_panes = "A8"

    # ==================== TAB 2: Compute_Registration ====================
    ws2 = wb.create_sheet("Compute_Registration")
    ws2["A1"] = "2027 Synchronized Pipeline Peak Compute Load (Joint Amplitude-Phase Registration)"
    ws2["A1"].font = title_f
    ws2["A2"] = "Source: pipeline_cycle_profiles_2026.csv & pipeline_registry_2026.tsv | Conformed Completed Runs: 1,600 x 60 cycle indices"
    ws2["A2"].font = note_f

    for idx, h in enumerate(["Metric", "Value", "Units", "Basis / Diagnostic"], 1):
        ws2.cell(4, idx, h)
    style_hdr(ws2, 4, 4)

    c1_rows = [
        ("Completed Final-Revision 2026 Runs", figs["counts"]["step1"]["completed_runs"], "Runs", "Excluded 52 ABORTED and 38 SUPERSEDED revisions", "#,##0"),
        ("Historical Mean Active Load (P_bar_hist)", s1["obs_mean_active_cu_exact"], "CU", "Grand mean of active_cu = total_cu - standby_cu", "0.00"),
        ("Synchronized Peak Compute Load (P_sync)", s1["sync_peak_cu_exact"], "CU", "Joint amplitude-phase warped-FPCA EM (26-RBF)", "0.0"),
        ("Compute Peak Factor (kappa_sync)", "=B7/B6", "Ratio", "SAP-2027 Section 3.1 (P_sync / P_bar_hist)", "0.000"),
        ("Second-Difference Step Noise Floor", s1["sigma_diff_floor_cu"], "CU", "Model-free high-frequency noise benchmark", "0.00"),
        ("Warped-FPCA EM Residual SD", s1["sigma_golden_cu"], "CU", "Closely matches 2nd-difference noise floor", "0.00"),
        ("1-Template Elastic Warping EM Residual SD", s1["sigma_1tpl_cu"], "CU", "Inflated by antithetic two-stage misfit", "0.00"),
        ("Log-Likelihood Advantage vs 1-Template EM", s1["ll_gain_vs_1tpl"], "nats", "Massive empirical dominance (+22,786 nats)", "#,##0"),
    ]
    for r_i, (nm, val, u, note, nf) in enumerate(c1_rows, 5):
        ws2.cell(r_i, 1, nm)
        ws2.cell(r_i, 2, val).number_format = nf
        ws2.cell(r_i, 3, u)
        ws2.cell(r_i, 4, note)
        style_row(ws2, r_i, 4, fill=hi_fill if r_i in (7, 8) else None, bold=(r_i in (7, 8)))
    cache["Compute_Registration"] = {"B8": s1["kappa_sync_exact"]}

    ws2["A14"] = "Specification Sensitivity and Rejected Functional Summaries"
    ws2["A14"].font = sec_f
    for idx, h in enumerate(["Estimator / Specification", "P_sync (CU)", "kappa_sync", "Posture Classification"], 1):
        ws2.cell(15, idx, h)
    style_hdr(ws2, 15, 4)

    r_cur = 16
    for v in s1["variants"]:
        ws2.cell(r_cur, 1, f"Honest family: {v['name']}")
        ws2.cell(r_cur, 2, v["peak_cu"]).number_format = "0.0"
        ws2.cell(r_cur, 3, f"=B{r_cur}/$B$6").number_format = "0.000"
        ws2.cell(r_cur, 4, f'=IF(C{r_cur}<Policy_Tracks_Inputs!$D$4,"Standard",IF(C{r_cur}<Policy_Tracks_Inputs!$D$5,"Burst-Elastic","Dedicated-Peak"))')
        style_row(ws2, r_cur, 4, fill=alt_fill if r_cur % 2 == 0 else None)
        cache["Compute_Registration"][f"C{r_cur}"] = v["kappa"]
        cache["Compute_Registration"][f"D{r_cur}"] = "Burst-Elastic"
        r_cur += 1
    for nm, rv in [
        ("Rejected: Cross-sectional mean profile", s1["rivals"]["agg_mean"]),
        ("Rejected: Per-curve GCV smoothing spline max", s1["rivals"]["spline_max"]),
        ("Rejected: Rigid cross-correlation shift alignment", s1["rivals"]["rigid_cc"]),
        ("Rejected: 1-Template Elastic Warping EM", s1["rivals"]["one_tpl_em"]),
        ("Rejected: Marchenko-Pastur FPCA denoising max", s1["rivals"]["fpca_mp"]),
        ("Rejected: Unsmoothed per-curve raw max", s1["rivals"]["raw_max"]),
    ]:
        ws2.cell(r_cur, 1, nm)
        ws2.cell(r_cur, 2, rv["peak_cu"]).number_format = "0.0"
        ws2.cell(r_cur, 3, rv["kappa"]).number_format = "0.000"
        post = "Standard" if rv["kappa"] < 2.0 else "Dedicated-Peak"
        ws2.cell(r_cur, 4, post)
        style_row(ws2, r_cur, 4)
        r_cur += 1

    for col, w in [("A", 44), ("B", 16), ("C", 16), ("D", 50)]:
        ws2.column_dimensions[col].width = w
    ws2.freeze_panes = "A5"

    # ==================== TAB 3: Ensemble_Covariance ====================
    ws3 = wb.create_sheet("Ensemble_Covariance")
    ws3["A1"] = "Unified 9-Model Anomaly Capture & Brier Skill (Partial-Information Probit Covariance)"
    ws3["A1"].font = title_f
    ws3["A2"] = "Source: shadow_triple_scores_2026.csv & model_calibration_registry_2026.json | 33,600 settled evaluations across 84 triples"
    ws3["A2"].font = note_f

    for idx, h in enumerate(["Metric", "Value", "Units", "Basis / Diagnostic"], 1):
        ws3.cell(4, idx, h)
    style_hdr(ws3, 4, 4)

    c2_rows = [
        ("Settled Shadow Evaluations (Q1 Normalized)", figs["counts"]["step2"]["total_shadow_rows"], "Rows", f"{figs['counts']['step2']['q1_percentage_rows_normalized']} Q1 rows divided by 100 per v9.2.0", "#,##0"),
        ("Observed Rotating 3-Model Triples", figs["counts"]["step2"]["unique_triples"], "Triples", "Complete C(9,3) coverage of M01 through M09", "#,##0"),
        ("Reconstructed 9-Model Latent Signal (V_9)", s2["v9_signal"], "Variance Share", "V_9 = v' Sigma^-1 v across all 9 models", "0.0000"),
        ("Unified 9-Model Top-10% Capture (C_9)", s2["c9_capture_exact"], "Proportion", "SAP-2027 Section 3.2 primary estimate", "0.0000"),
        ("Unified 9-Model Brier Skill Score (BSS_9)", s2["bss9_skill_exact"], "Skill Score", "Relative to 10% base-rate Brier 0.09", "0.0000"),
        ("Mean Core Cluster Pairwise Correlation (M01-M06)", s2["mean_core_corr"], "Correlation", "High redundancy across Core-Ledger scorers", "0.000"),
        ("Mean Specialist Pairwise Correlation (M07-M09)", s2["mean_spec_corr"], "Correlation", "Near-orthogonal specialist signals", "0.000"),
        ("3-Model Empirical Optimal Brier Score", s2["brier_closure"]["emp_opt_brier"], "Brier Score", "Observed out-of-sample across 84 triples", "0.00000"),
        ("3-Model Predicted Optimal Brier Score", s2["brier_closure"]["pred_opt_brier"], "Brier Score", "Zero-free-parameter probit closure", "0.00000"),
        ("3-Model Linear Pool Brier Score (Rejected)", s2["brier_closure"]["lin_brier"], "Brier Score", "Severe under-extremization on observed triples", "0.00000"),
        ("3-Model Naive Bayes Brier Score (Rejected)", s2["brier_closure"]["nb_brier"], "Brier Score", "Severe double-counting on observed triples", "0.00000"),
    ]
    for r_i, (nm, val, u, note, nf) in enumerate(c2_rows, 5):
        ws3.cell(r_i, 1, nm)
        ws3.cell(r_i, 2, val).number_format = nf
        ws3.cell(r_i, 3, u)
        ws3.cell(r_i, 4, note)
        style_row(ws3, r_i, 4, fill=hi_fill if r_i in (8, 9) else None, bold=(r_i in (8, 9)))

    ws3["A17"] = "Reconstructed 9x9 Latent Probit Covariance Matrix (Sigma_hat)"
    ws3["A17"].font = sec_f
    m_ids = [f"M0{i+1}" for i in range(9)]
    ws3.cell(18, 1, "Model")
    for idx, mid in enumerate(m_ids, 2):
        ws3.cell(18, idx, mid)
    style_hdr(ws3, 18, 10)
    for r_i, mid in enumerate(m_ids, 19):
        ws3.cell(r_i, 1, mid)
        for c_i, val in enumerate(s2["sigma_hat"][r_i - 19], 2):
            ws3.cell(r_i, c_i, val).number_format = "0.0000"
        style_row(ws3, r_i, 10, fill=alt_fill if r_i % 2 == 0 else None)

    for col, w in [("A", 44), ("B", 14), ("C", 16), ("D", 44)] + [(openpyxl.utils.get_column_letter(i), 10) for i in range(5, 11)]:
        ws3.column_dimensions[col].width = w
    ws3.freeze_panes = "A5"

    # ==================== TAB 4: Batch_SLA_Forecast ====================
    ws4 = wb.create_sheet("Batch_SLA_Forecast")
    ws4["A1"] = "2027 Stress-Batch SLA Breach & Excess Forecast (Hierarchical Label-Proportion MLE)"
    ws4["A1"].font = title_f
    ws4["A2"] = "Source: batch_transaction_features_2026.csv, batch_settlement_audits_2026.sqlite, scheduled_2027_stress_batches.csv"
    ws4["A2"].font = note_f

    for idx, h in enumerate(["Metric", "Value", "Units", "Basis / Diagnostic"], 1):
        ws4.cell(4, idx, h)
    style_hdr(ws4, 4, 4)

    c3_rows = [
        ("Finalized 2026 Historical Batches", figs["counts"]["step3"]["finalized_hist_batches"], "Batches", f"Excluded {figs['counts']['step3']['superseded_prelim_audits']} SUPERSEDED_PRELIM records", "#,##0"),
        ("Scheduled 2027 Stress Batches (60 txns each)", figs["counts"]["step3"]["scheduled_2027_batches"], "Batches", "SLA breach cutoff >= 45 exceptions (75%)", "#,##0"),
        ("Estimated Latent Batch Dispersion (tau_hat)", s3["tau_hat"], "Log-odds SD", "Hierarchical 25-node Gauss-Hermite LLP MLE", "0.000"),
        ("Expected 2027 Breaching Stress Batches (E[N_breach])", s3["expected_breaches_exact"], "Batches", "Exact Poisson-Binomial integration over tau_hat", "0.00"),
        ("Expected 2027 Excess Exceptions (E[Excess])", s3["expected_excess_exact"], "Exceptions", "Sum of E[max(0, K_b - 44)] across 200 batches", "0.0"),
        ("Historical Marginal LL: Hierarchical LLP", s3["ll_hllp"], "log-lik", "Primary Logit GH-25 specification", "0.0"),
        ("LL Advantage vs Batch-Mean GLMM", "=B10-B12", "nats", "Refutes batch-mean GLMM (+30.9 nats)", "0.0"),
        ("Historical Marginal LL: Batch-Mean GLMM (Rejected)", s3["ll_batch_glmm"], "log-lik", "Over-forecasts 121.26 breaches (+97%)", "0.0"),
        ("Historical Marginal LL: 14-Feature GLMM (Rejected)", s3["ll_batch_14feat_glmm"], "log-lik", "Over-forecasts 118.65 breaches (+93%)", "0.0"),
        ("Historical Marginal LL: Plain LLP tau=0 (Rejected)", s3["ll_plain_llp"], "log-lik", "Under-forecasts 41.30 breaches (-970.2 nats)", "0.0"),
    ]
    for r_i, (nm, val, u, note, nf) in enumerate(c3_rows, 5):
        ws4.cell(r_i, 1, nm)
        ws4.cell(r_i, 2, val).number_format = nf
        ws4.cell(r_i, 3, u)
        ws4.cell(r_i, 4, note)
        style_row(ws4, r_i, 4, fill=hi_fill if r_i in (8, 9) else None, bold=(r_i in (8, 9)))
    cache["Batch_SLA_Forecast"] = {"B11": s3["ll_gain_vs_glmm"]}

    ws4["A16"] = "Hierarchical LLP Specification Variants & Rejected Shortcuts"
    ws4["A16"].font = sec_f
    for idx, h in enumerate(["Model / Variant", "E[N_breach]", "E[Excess]", "Implied Exposure at Adopted C_9 (AUD M)"], 1):
        ws4.cell(17, idx, h)
    style_hdr(ws4, 17, 4)

    r_cur = 18
    for v in s3["variants"]:
        ws4.cell(r_cur, 1, f"Honest family: {v['name']}")
        ws4.cell(r_cur, 2, v["breaches"]).number_format = "0.00"
        ws4.cell(r_cur, 3, v["excess"]).number_format = "0.0"
        ws4.cell(r_cur, 4, f"=(1-Ensemble_Covariance!$B$8)*B{r_cur}*Policy_Tracks_Inputs!$B$14").number_format = "0.000"
        style_row(ws4, r_cur, 4, fill=alt_fill if r_cur % 2 == 0 else None)
        cache["Batch_SLA_Forecast"][f"D{r_cur}"] = (1.0 - s2["c9_capture_exact"]) * v["breaches"] * tr["unit_penalty_m"]
        r_cur += 1
    for nm, rv in [
        ("Rejected: Batch-Mean Binomial GLMM", s3["rivals"]["batch_glmm"]),
        ("Rejected: 14-Feature Mean+SD+Cov Batch GLMM", s3["rivals"]["batch_14feat_glmm"]),
        ("Rejected: Batch-Mean Binomial GLM", s3["rivals"]["batch_glm"]),
        ("Rejected: Plain LLP (tau = 0)", s3["rivals"]["plain_llp_tau0"]),
        ("Rejected: Joined-Row Batch-Rate Logit", s3["rivals"]["joined_logit"]),
    ]:
        ws4.cell(r_cur, 1, nm)
        ws4.cell(r_cur, 2, rv["breaches"]).number_format = "0.00"
        ws4.cell(r_cur, 3, rv["excess"]).number_format = "0.0"
        ws4.cell(r_cur, 4, f"=(1-Ensemble_Covariance!$B$8)*B{r_cur}*Policy_Tracks_Inputs!$B$14").number_format = "0.000"
        style_row(ws4, r_cur, 4)
        cache["Batch_SLA_Forecast"][f"D{r_cur}"] = (1.0 - s2["c9_capture_exact"]) * rv["breaches"] * tr["unit_penalty_m"]
        r_cur += 1

    for col, w in [("A", 46), ("B", 16), ("C", 16), ("D", 44)]:
        ws4.column_dimensions[col].width = w
    ws4.freeze_panes = "A5"

    # ==================== TAB 5: Policy_Tracks_Inputs ====================
    ws5 = wb.create_sheet("Policy_Tracks_Inputs")
    ws5["A1"] = "Ratified SAP-2027 Track Boundaries and Policy Inputs (Verbatim from Ratified_Nov2026)"
    ws5["A1"].font = title_f
    for idx, h in enumerate(["Code", "Track / Tier Label", "Lower Inclusive", "Upper Exclusive", "Funded Reserve (AUD M)", "Status"], 1):
        ws5.cell(3, idx, h)
    style_hdr(ws5, 3, 6)
    t_rows = [
        ("CP-0", "Standard Compute", 0.00, tr["compute_lines"][0], None, "Compute Posture"),
        ("CP-1", "Burst-Elastic Compute", tr["compute_lines"][0], tr["compute_lines"][1], None, "Compute Posture"),
        ("CP-2", "Dedicated-Peak Compute", tr["compute_lines"][1], None, None, "Compute Posture"),
        ("", "", None, None, None, ""),
        ("", "", None, None, None, ""),
        ("RT-1", "Tier-1 Standard Reserve", 0.00, tr["reserve_lines"][0], tr["tier1_fund_m"], "AUTHORIZED"),
        ("RT-2", "Tier-2 Elevated SLA Reserve", tr["reserve_lines"][0], tr["reserve_lines"][1], tr["tier2_fund_m"], "AUTHORIZED"),
        ("RT-3", "Tier-3 Containment / Hold", tr["reserve_lines"][1], None, 0.00, "HELD_IN_CONTAINMENT"),
    ]
    for r_i, row in enumerate(t_rows, 4):
        if not row[0]:
            continue
        for c_i, val in enumerate(row, 1):
            cell = ws5.cell(r_i, c_i, val)
            if c_i in (3, 4, 5) and val is not None:
                cell.number_format = "0.00"
        style_row(ws5, r_i, 6)

    ws5["A13"] = "Policy Parameter"
    ws5["B13"] = "Value"
    ws5["C13"] = "Units"
    style_hdr(ws5, 13, 3, fill=sub_fill, font=bold_f)
    p_rows = [
        ("Unit SLA Breach Penalty", tr["unit_penalty_m"], "AUD Millions per breaching stress batch"),
        ("Reference Anomaly Base Rate", tr["base_rate"], "Proportion (reference Brier = 0.09)"),
        ("Scheduled 2027 Batch Size", tr["batch_size"], "Transactions per batch"),
        ("Stress Batch SLA Breach Threshold", tr["breach_cut"], "Exceptions per batch (75%)"),
    ]
    for r_i, (nm, val, u) in enumerate(p_rows, 14):
        ws5.cell(r_i, 1, nm)
        ws5.cell(r_i, 2, val).number_format = "0.00" if isinstance(val, float) else "#,##0"
        ws5.cell(r_i, 3, u)
        style_row(ws5, r_i, 3)
    for col, w in [("A", 34), ("B", 30), ("C", 36), ("D", 18), ("E", 22), ("F", 24)]:
        ws5.column_dimensions[col].width = w

    # ==================== TAB 6: Data_Audit_Notes ====================
    ws6 = wb.create_sheet("Data_Audit_Notes")
    ws6["A1"] = "Archive Conformation Audit Trail, Exclusions, and Governance Citations"
    ws6["A1"].font = title_f
    for idx, h in enumerate(["Audit Item", "Disposition / Count", "Governing Citation"], 1):
        ws6.cell(3, idx, h)
    style_hdr(ws6, 3, 3)
    notes = [
        ("Valuation as-of date", "31 December 2026 (AUD)", "SAP-2027 Section 1.1"),
        ("Track schedule authority", "Ratified_Nov2026 only; Provisional_Aug2026 excluded", "SAP-2027 Section 1.3; Nov 2026 correspondence"),
        ("Excluded non-calibration files", "meridian8_2025_postmortem.pdf, compute_vendor_tariffs_2026.xlsx, support_ticket_queue_2026.csv", "SAP-2027 Section 1.2"),
        ("Pipeline profile conformation", "1,600 COMPLETED runs (96,000 rows); 52 ABORTED and 38 SUPERSEDED revisions excluded; standby_cu deducted", "SAP-2027 Sections 2.1 & 3.1"),
        ("Shadow score conformation", "33,600 evaluations across 84 triples; Q1 2026 percentage scores divided by 100.0 per v9.2.0 cutover", "SAP-2027 Section 2.2; Changelog v9.2.0"),
        ("Batch settlement conformation", "600 FINALIZED historical batches (45 SUPERSEDED_PRELIM audit_version=1 excluded); 200 scheduled 2027 batches", "SAP-2027 Section 2.3; Changelog v9.1.2"),
        ("Estimation reproducibility", "Primary estimators are deterministic EM, matrix inversion, and 25-node Gauss-Hermite quadrature (MC sensitivity seed 18806)", "External Risk Assurance verification"),
    ]
    for r_i, (a, b, c) in enumerate(notes, 4):
        ws6.cell(r_i, 1, a)
        ws6.cell(r_i, 2, b)
        ws6.cell(r_i, 3, c)
        style_row(ws6, r_i, 3, fill=alt_fill if r_i % 2 == 0 else None)
    for col, w in [("A", 32), ("B", 72), ("C", 40)]:
        ws6.column_dimensions[col].width = w

    out_path = Path(golden_dir) / "yarra_2027_meridian9_forecast.xlsx"
    wb.save(str(out_path))
    _inject_cached_values(out_path, cache)
    ts = GOLDEN_TIMESTAMPS["yarra_2027_meridian9_forecast.xlsx"]
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Cynthia Roth",
        last_by="Cynthia Roth",
        created="2027-01-02T01:14:20Z",
        modified=ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="MERIDIAN-9 2027 Statistical Forecast and Assurance Audit Workbook",
        excel=True,
        company="Yarra Predictive Systems Pty Ltd",
    )
    return out_path


def build_goldens(task_dir, figs):
    task_dir = Path(task_dir)
    gdir = task_dir / "golden"
    gdir.mkdir(parents=True, exist_ok=True)
    # Remove any stray files
    for p in gdir.iterdir():
        if p.is_file():
            p.unlink()
    write_mandate_json(gdir, figs)
    write_forecast_xlsx(gdir, figs)
    postprocess.own_mtimes(str(gdir), GOLDEN_TIMESTAMPS)
    postprocess.zip_folder(str(gdir), str(task_dir / "golden.zip"), zone="Australia/Melbourne")
    return sorted(p.name for p in gdir.iterdir())


if __name__ == "__main__":
    td = Path(__file__).resolve().parent.parent
    figs = json.loads((td / "generator" / "figures.json").read_text(encoding="utf-8"))
    print("Built goldens:", build_goldens(td, figs))
