#!/usr/bin/env python3
"""
deliver.py -- Builds the two golden deliverables for task4 (Architecture 19):
  1. yarra_2027_meridian9_mandate.json
  2. yarra_2027_meridian9_forecast.xlsx (6 authentic domain-native tabs, live
     Excel formulas with injected cached values, postprocessed via postprocess.py)
and cuts task4/golden.zip with distinct post-as_of timestamps.
"""
import datetime as dt
import json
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
                "annual_windows": tr["annual_windows"],
                "unit_penalty_aud_m": tr["unit_penalty_m"],
                "exposure_multiplier_aud_m": tr["exposure_mult_m"],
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
            "stationary_risk_exceedance_p_stat": {
                "estimate": s2["p_stat"],
                "unrounded": s2["p_stat_exact"],
                "band": s2["p_stat_band"],
                "risk_threshold": tr["c_risk"],
            },
            "stationary_expected_excess_risk_e_stat": {
                "estimate": s2["ex_stat"],
                "unrounded": s2["ex_stat_exact"],
                "band": s2["ex_stat_band"],
            },
            "unbuffered_burst_breach_prob_p_burst": {
                "estimate": s3["p_burst"],
                "unrounded": s3["p_burst_exact"],
                "band": s3["p_burst_band"],
                "burst_ceiling_cu": tr["c_burst"],
            },
            "unbuffered_expected_excess_load_cu": {
                "estimate": s3["ex_burst"],
                "unrounded": s3["ex_burst_exact"],
                "band": s3["ex_burst_band"],
            },
        },
        "empirical_diagnostics": {
            "step1_noise_floor_diff_cu": s1["sigma_diff_floor_cu"],
            "step1_warped_fpca_resid_sd_cu": s1["sigma_golden_cu"],
            "step1_ll_gain_over_single_template_nats": s1["ll_gain_vs_1tpl"],
            "step2_fk_killed_ou_ll": s2["ll_fk"],
            "step2_nonpref_ou_ll": s2["ll_nonpref_ou"],
            "step2_ll_gain_over_nonpref_ou_nats": s2["ll_gain_vs_ou"],
            "step3_buffered_time_reversibility_lag1_z": s3["tr1_z"],
            "step3_buffered_time_reversibility_lag2_z": s3["tr2_z"],
            "step3_min_phase_resid_c3_z": s3["c3_min_z"],
            "step3_nmp_resid_c3_z": s3["c3_prim_z"],
            "step3_johnson_su_ll_gain_over_min_phase_nats": s3["ll_ng_gain"],
        },
        "conformed_archive_counts": figs["counts"],
        "rejected_alternatives": [
            {
                "posture": "Standard Compute + Tier-1 Standard Reserve (AUD 5.0M)",
                "exposure_aud_m": figs["routes"]["reflex"]["exposure_m"],
                "kappa_sync": figs["routes"]["reflex"]["kappa"],
                "rejection_basis": (
                    f"Cross-sectional averaging smears warped runs (resid SD {s1['sigma_agg_resid_cu']:.2f} vs "
                    f"{s1['sigma_diff_floor_cu']:.2f} CU floor); LOCF risk weighting ignores state-dependent polling "
                    f"(losing {s2['ll_gain_vs_ou']:.1f} nats vs killed-OU); raw buffered Y collapses tail excess by 97%."
                ),
            },
            {
                "posture": "Dedicated-Peak Compute + Tier-3 Containment / Hold",
                "exposure_aud_m": figs["routes"]["rigorous"]["exposure_m"],
                "kappa_sync": figs["routes"]["rigorous"]["kappa"],
                "rejection_basis": (
                    f"Per-curve GCV-spline / local peak-centering / 1-template stacking loses {s1['ll_gain_vs_1tpl']:,.0f} "
                    f"nats vs joint amplitude-phase registration; non-preferential CT-OU MLE loses {s2['ll_gain_vs_ou']:.1f} nats; "
                    f"invertible minimum-phase MA(3) violates time-reversibility (z = {s3['tr1_z']:.1f}) and loses {s3['ll_ng_gain']:,.1f} nats."
                ),
            },
            {
                "posture": "Burst-Elastic Compute + Tier-1 Standard Reserve (AUD 5.0M)",
                "exposure_aud_m": figs["routes"]["s3_min_phase"]["exposure_m"],
                "kappa_sync": s1["kappa_sync"],
                "rejection_basis": (
                    f"Using invertible minimum-phase MA(3) deconvolution ({s3['rivals']['min_phase_ma3']['ex_burst']:.3f} CU) "
                    f"leaves 3rd-order residual dependence (c3z = {s3['c3_min_z']:.1f}) and forfeits {s3['ll_ng_gain']:,.1f} nats of non-Gaussian likelihood."
                ),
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
    c1, c2, c3 = figs["counts"]["step1"], figs["counts"]["step2"], figs["counts"]["step3"]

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

    def style_hdr(ws, row, cols, labels, fill=navy_fill, font=white_bold):
        for c_i, lab in zip(cols, labels):
            cell = ws.cell(row, c_i, lab)
            cell.fill = fill
            cell.font = font
            cell.border = bdr
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    # ---------------- TAB 1: Executive_Mandate ----------------
    ws1 = wb.active
    ws1.title = "Executive_Mandate"
    ws1["A1"] = "YARRA PREDICTIVE SYSTEMS PTY LTD - 2027 MERIDIAN-9 ROLLOUT DETERMINATION"
    ws1["A1"].font = title_f
    ws1["A2"] = "Statistical Assurance Policy SAP-2027-R1 | Valuation As-Of: 31 December 2026 | Currency: AUD | Authority: Ratified_Nov2026"
    ws1["A2"].font = note_f

    ws1["A4"] = "Executive Recommendation"
    ws1["A4"].font = sec_f
    ws1["A5"] = (
        "AUTHORIZE January 2027 MERIDIAN-9 rollout on Burst-Elastic Compute (CP-1) with Tier-2 Elevated SLA Reserve "
        "(RT-2, AUD 7.5M funded), rejecting Standard/Dedicated-Peak Compute, Tier-1 Reserve (AUD 5.0M), and Tier-3 Containment / Hold."
    )
    ws1["A5"].font = bold_f
    ws1["A5"].fill = hi_fill
    ws1.merge_cells("A5:F5")

    style_hdr(ws1, 7, [1, 2, 3, 4, 5, 6], ["Operating Axis / Determination", "Adopted Value", "Ratified Lower", "Ratified Upper", "Units / Basis", "Classification"])
    ws1["A8"] = "Compute_Peak_Factor (kappa_sync)"
    ws1["B8"] = "=Compute_Registration!B8"
    ws1["C8"] = "=Policy_Tracks_Inputs!C7"
    ws1["D8"] = "=Policy_Tracks_Inputs!D7"
    ws1["E8"] = "Ratio (P_sync / P_bar_hist)"
    ws1["F8"] = '=IF(B8<Policy_Tracks_Inputs!D6,"Standard Compute",IF(B8<Policy_Tracks_Inputs!D7,"Burst-Elastic Compute","Dedicated-Peak Compute"))'

    ws1["A9"] = "Annual_SLA_Exposure_M"
    ws1["B9"] = "=Policy_Tracks_Inputs!B22*Adaptive_Risk_Stationary!B7*Buffer_Burst_Deconv!B8"
    ws1["C9"] = "=Policy_Tracks_Inputs!C14"
    ws1["D9"] = "=Policy_Tracks_Inputs!D14"
    ws1["E9"] = "AUD Millions (178.0 * P_stat * E_burst_excess)"
    ws1["F9"] = '=IF(B9<Policy_Tracks_Inputs!D13,"Tier-1 Standard Reserve",IF(B9<Policy_Tracks_Inputs!D14,"Tier-2 Elevated SLA Reserve","Tier-3 Containment / Hold"))'

    ws1["A10"] = "Rollout Authorization Status"
    ws1["B10"] = '=IF(B9<Policy_Tracks_Inputs!D14,"AUTHORIZED","HELD_IN_CONTAINMENT")'
    ws1["C10"] = "=Policy_Tracks_Inputs!E14"
    ws1["D10"] = None
    ws1["E10"] = "Funded Reserve (AUD M) in Col C"
    ws1["F10"] = '=B10&" | "&F8&" | "&F9'

    for r_i in (8, 9, 10):
        for c_i in range(1, 7):
            cell = ws1.cell(r_i, c_i)
            cell.font = bold_f if c_i in (1, 2, 6) else reg_f
            cell.border = bdr
    ws1["B8"].number_format = "0.000"
    ws1["C8"].number_format = "0.00"
    ws1["D8"].number_format = "0.00"
    ws1["B9"].number_format = "$#,##0.000"
    ws1["C9"].number_format = "$#,##0.00"
    ws1["D9"].number_format = "$#,##0.00"
    ws1["C10"].number_format = "$#,##0.0"

    ws1["A12"] = "Six Primary 2027 Statistical Forecasts (Independent Steps 1 through 3)"
    ws1["A12"].font = sec_f
    style_hdr(ws1, 13, [1, 2, 3, 4, 5, 6], ["Independent Step", "Forecast Quantity", "Point Estimate", "Band Low", "Band High", "Source Tab"])
    f_rows = [
        ("Step 1 (SAP-2027 3.1)", "Synchronized Peak Compute Load P_sync (CU)", "=Compute_Registration!B7", s1["sync_peak_cu_band"][0], s1["sync_peak_cu_band"][1], "Compute_Registration", "0.0"),
        ("Step 1 (SAP-2027 3.1)", "Compute Peak Factor kappa_sync", "=Compute_Registration!B8", s1["kappa_sync_band"][0], s1["kappa_sync_band"][1], "Compute_Registration", "0.000"),
        ("Step 2 (SAP-2027 3.2)", "Stationary Risk Exceedance P_stat (X > 1.40)", "=Adaptive_Risk_Stationary!B7", s2["p_stat_band"][0], s2["p_stat_band"][1], "Adaptive_Risk_Stationary", "0.0000"),
        ("Step 2 (SAP-2027 3.2)", "Stationary Expected Excess Risk E_stat_excess", "=Adaptive_Risk_Stationary!B8", s2["ex_stat_band"][0], s2["ex_stat_band"][1], "Adaptive_Risk_Stationary", "0.0000"),
        ("Step 3 (SAP-2027 3.3)", "Unbuffered Burst Breach Prob P_burst (X > 405 CU)", "=Buffer_Burst_Deconv!B7", s3["p_burst_band"][0], s3["p_burst_band"][1], "Buffer_Burst_Deconv", "0.0000"),
        ("Step 3 (SAP-2027 3.3)", "Unbuffered Expected Excess Load E_burst_excess (CU)", "=Buffer_Burst_Deconv!B8", s3["ex_burst_band"][0], s3["ex_burst_band"][1], "Buffer_Burst_Deconv", "0.000"),
    ]
    for offset, (st_lbl, q_lbl, f_str, blo, bhi, src_tab, num_fmt) in enumerate(f_rows):
        r_i = 14 + offset
        vals = [st_lbl, q_lbl, f_str, blo, bhi, src_tab]
        for c_i, v in enumerate(vals, 1):
            cell = ws1.cell(r_i, c_i, v)
            cell.font = bold_f if c_i == 3 else reg_f
            cell.border = bdr
            if r_i % 2 == 1:
                cell.fill = alt_fill
            if c_i in (3, 4, 5):
                cell.number_format = num_fmt

    cache["Executive_Mandate"] = {
        "B8": s1["kappa_sync_exact"],
        "C8": tr["compute_lines"][0],
        "D8": tr["compute_lines"][1],
        "F8": m["compute_posture"],
        "B9": m["annual_sla_exposure_m_exact"],
        "C9": tr["reserve_lines"][0],
        "D9": tr["reserve_lines"][1],
        "F9": m["reserve_tier"],
        "B10": m["rollout_status"],
        "C10": tr["tier2_fund_m"],
        "F10": m["call_label"],
        "C14": s1["sync_peak_cu_exact"],
        "C15": s1["kappa_sync_exact"],
        "C16": s2["p_stat_exact"],
        "C17": s2["ex_stat_exact"],
        "C18": s3["p_burst_exact"],
        "C19": s3["ex_burst_exact"],
    }
    for col, w in [("A", 30), ("B", 46), ("C", 16), ("D", 16), ("E", 34), ("F", 34)]:
        ws1.column_dimensions[col].width = w
    ws1.freeze_panes = "A8"

    # ---------------- TAB 2: Compute_Registration ----------------
    ws2 = wb.create_sheet("Compute_Registration")
    ws2["A1"] = "Step 1: Synchronized 2027 Pipeline Compute Peak Registration (SAP-2027 Section 3.1)"
    ws2["A1"].font = title_f
    ws2["A2"] = "Method: Joint Amplitude-Phase Warped-FPCA EM on 1,600 completed 60-step profiles (net of cluster standby_cu)"
    ws2["A2"].font = note_f

    style_hdr(ws2, 4, [1, 2, 3], ["Metric", "Value", "Notes"])
    s1_rows = [
        ("Completed 2026 runs (latest revision, COMPLETED)", c1["completed_runs"], "52 aborted & 38 superseded excluded", "#,##0"),
        ("Grand mean active compute load P_bar_hist (CU)", s1["obs_mean_active_cu_exact"], "96,000 active_cu observations", "0.0000"),
        ("Synchronized peak compute load P_sync (CU)", s1["sync_peak_cu_exact"], "Primary 26-knot RBF warped-FPCA EM", "0.0000"),
        ("Compute Peak Factor kappa_sync", "=B7/B6", "Evaluated unrounded vs [2.00, 2.95)", "0.0000"),
        ("Residual SD of Joint Warped-FPCA EM (CU)", s1["sigma_golden_cu"], "Near second-difference floor", "0.00"),
        ("Model-free second-difference noise floor (CU)", s1["sigma_diff_floor_cu"], "Direct d2 variance / 6 floor", "0.00"),
        ("Log-likelihood gain over 1-template warping EM (nats)", s1["ll_gain_vs_1tpl"], "Refutes single-template & local peak centering", "#,##0"),
    ]
    for offset, (lab, val, nt, fmt) in enumerate(s1_rows):
        r_i = 5 + offset
        ws2.cell(r_i, 1, lab).font = bold_f if r_i in (7, 8) else reg_f
        c_v = ws2.cell(r_i, 2, val)
        c_v.font = bold_f if r_i in (7, 8) else reg_f
        c_v.number_format = fmt
        ws2.cell(r_i, 3, nt).font = note_f
        for ci in range(1, 4):
            ws2.cell(r_i, ci).border = bdr

    ws2["A14"] = "16-Variant Sensitivity Battery (All Burst-Elastic Compute)"
    ws2["A14"].font = sec_f
    style_hdr(ws2, 15, [1, 2, 3], ["Specification", "P_sync (CU)", "kappa_sync"])
    for idx, v in enumerate(s1["variants"], 16):
        ws2.cell(idx, 1, v["name"]).font = reg_f
        c2_ = ws2.cell(idx, 2, v["peak_cu"])
        c3_ = ws2.cell(idx, 3, f"=B{idx}/$B$6")
        c2_.number_format = "0.00"
        c3_.number_format = "0.0000"
        for ci in range(1, 4):
            ws2.cell(idx, ci).border = bdr
    r_v_end1 = 15 + len(s1["variants"])
    ws2.cell(r_v_end1 + 2, 1, "Rejected Rivals (Empirical Consistency Failures)").font = sec_f
    style_hdr(ws2, r_v_end1 + 3, [1, 2, 3], ["Rival Estimator", "Peak (CU)", "kappa_sync"])
    riv1 = [
        ("Cross-sectional timestamp mean", s1["rivals"]["agg_mean"]["peak_cu"], s1["rivals"]["agg_mean"]["kappa"]),
        ("Per-curve GCV smoothing spline max", s1["rivals"]["spline_max"]["peak_cu"], s1["rivals"]["spline_max"]["kappa"]),
        ("Rigid cross-correlation shift alignment", s1["rivals"]["rigid_cc"]["peak_cu"], s1["rivals"]["rigid_cc"]["kappa"]),
        ("Single-template elastic warping EM", s1["rivals"]["one_tpl_em"]["peak_cu"], s1["rivals"]["one_tpl_em"]["kappa"]),
        ("FPCA-MP denoised per-curve max", s1["rivals"]["fpca_mp"]["peak_cu"], s1["rivals"]["fpca_mp"]["kappa"]),
        ("Local Gaussian peak centering (offset alignment)", s1["rivals"]["local_peak_reg"]["peak_cu"], s1["rivals"]["local_peak_reg"]["kappa"]),
        ("Raw per-curve maximum", s1["rivals"]["raw_max"]["peak_cu"], s1["rivals"]["raw_max"]["kappa"]),
    ]
    for offset, (nm, pk, kp) in enumerate(riv1):
        rr = r_v_end1 + 4 + offset
        ws2.cell(rr, 1, nm).font = reg_f
        ws2.cell(rr, 2, pk).number_format = "0.0"
        ws2.cell(rr, 3, kp).number_format = "0.000"
        for ci in range(1, 4):
            ws2.cell(rr, ci).border = bdr

    cache["Compute_Registration"] = {"B8": s1["kappa_sync_exact"]}
    for idx, v in enumerate(s1["variants"], 16):
        cache["Compute_Registration"][f"C{idx}"] = v["peak_cu"] / s1["obs_mean_active_cu_exact"]
    for col, w in [("A", 50), ("B", 18), ("C", 42)]:
        ws2.column_dimensions[col].width = w
    ws2.freeze_panes = "A5"

    # ---------------- TAB 3: Adaptive_Risk_Stationary ----------------
    ws3 = wb.create_sheet("Adaptive_Risk_Stationary")
    ws3["A1"] = "Step 2: Stationary Fixed-Clock Risk Exceedance Forecast (SAP-2027 Section 3.2)"
    ws3["A1"].font = title_f
    ws3["A2"] = "Method: Exact Full-Path Killed-Generator Feynman-Kac OU MLE across 800 active 160-hour adaptive streams"
    ws3["A2"].font = note_f

    style_hdr(ws3, 4, [1, 2, 3], ["Metric", "Value", "Notes"])
    s2_rows = [
        ("Active production streams (160h window each)", c2["active_production_streams"], f"{c2['excluded_streams']} TEST_SHADOW/DECOMMISSIONED excluded", "#,##0"),
        ("Conformed unique risk observations", c2["conformed_active_events"], f"{c2['duplicate_retransmissions_dropped']} duplicate retransmissions dropped", "#,##0"),
        ("Stationary fixed-clock P_stat = P(X > 1.40)", s2["p_stat_exact"], "Primary uncapped full-path FK MLE (G=75)", "0.00000"),
        ("Stationary expected excess E_stat_excess = E[(X-1.40)_+]", s2["ex_stat_exact"], "Stationary OU normal tail expectation", "0.00000"),
        ("Fitted stationary OU mean mu / SD / reversion theta", f"{s2['mu_hat']:+.4f} / {s2['sd_hat']:.3f} / {s2['theta_hat']:.3f}", "Per-hour reversion rate", "@"),
        ("Fitted polling rate lam0 (/hr) / state elasticity gamma", f"{s2['lam0_hat']:.4f} / {s2['gamma_hat']:.3f}", "State-dependent Poisson polling", "@"),
        ("Joint full-path LL gain over non-preferential CT-OU (nats)", s2["ll_gain_vs_ou"], f"FK LL {s2['ll_fk']:.1f} vs Non-Pref OU {s2['ll_nonpref_ou']:.1f}", "#,##0.0"),
    ]
    for offset, (lab, val, nt, fmt) in enumerate(s2_rows):
        r_i = 5 + offset
        ws3.cell(r_i, 1, lab).font = bold_f if r_i in (7, 8) else reg_f
        c_v = ws3.cell(r_i, 2, val)
        c_v.font = bold_f if r_i in (7, 8) else reg_f
        if fmt != "@":
            c_v.number_format = fmt
        ws3.cell(r_i, 3, nt).font = note_f
        for ci in range(1, 4):
            ws3.cell(r_i, ci).border = bdr

    ws3["A14"] = "13-Variant Killed-OU Feynman-Kac Sensitivity Battery"
    ws3["A14"].font = sec_f
    style_hdr(ws3, 15, [1, 2, 3], ["Specification", "P_stat", "E_stat_excess"])
    for idx, v in enumerate(s2["variants"], 16):
        ws3.cell(idx, 1, v["name"]).font = reg_f
        ws3.cell(idx, 2, v["p_stat"]).number_format = "0.0000"
        ws3.cell(idx, 3, v["ex_stat"]).number_format = "0.0000"
        for ci in range(1, 4):
            ws3.cell(idx, ci).border = bdr
    r_v_end2 = 15 + len(s2["variants"])
    ws3.cell(r_v_end2 + 2, 1, "Rejected Rivals (Preferential Sampling Bias)").font = sec_f
    style_hdr(ws3, r_v_end2 + 3, [1, 2, 3], ["Rival Estimator", "P_stat", "E_stat_excess"])
    riv2 = [
        ("Raw empirical exceedance across logged rows", s2["rivals"]["raw_emp"]["p_stat"], s2["rivals"]["raw_emp"]["ex_stat"]),
        ("Equal-weighted per-stream mean rate", s2["rivals"]["stream_mean"]["p_stat"], s2["rivals"]["stream_mean"]["ex_stat"]),
        ("LOCF gap-duration weighted rate", s2["rivals"]["locf_gap"]["p_stat"], s2["rivals"]["locf_gap"]["ex_stat"]),
        ("Trapezoidal time-weighted integration", s2["rivals"]["trapezoid"]["p_stat"], s2["rivals"]["trapezoid"]["ex_stat"]),
        ("Uniform hourly linear interpolation", s2["rivals"]["hourly_interp"]["p_stat"], s2["rivals"]["hourly_interp"]["ex_stat"]),
        ("Non-preferential CT-OU transition MLE", s2["rivals"]["naive_ou_mle"]["p_stat"], s2["rivals"]["naive_ou_mle"]["ex_stat"]),
        ("Naive Exponential/Cox gap-intensity IIW", s2["rivals"]["naive_cox_iiw"]["p_stat"], s2["rivals"]["naive_cox_iiw"]["ex_stat"]),
        ("Right-censored 1.0h short-gap IIW", s2["rivals"]["short_gap_iiw_10h"]["p_stat"], s2["rivals"]["short_gap_iiw_10h"]["ex_stat"]),
        ("Right-censored 0.5h short-gap IIW", s2["rivals"]["short_gap_iiw_05h"]["p_stat"], s2["rivals"]["short_gap_iiw_05h"]["ex_stat"]),
        ("Right-censored 0.1h short-gap IIW", s2["rivals"]["short_gap_iiw_01h"]["p_stat"], s2["rivals"]["short_gap_iiw_01h"]["ex_stat"]),
        ("Over-corrected aggressive IIW (gamma=2.1)", s2["rivals"]["over_iiw"]["p_stat"], s2["rivals"]["over_iiw"]["ex_stat"]),
    ]
    for offset, (nm, pv, ev) in enumerate(riv2):
        rr = r_v_end2 + 4 + offset
        ws3.cell(rr, 1, nm).font = reg_f
        ws3.cell(rr, 2, pv).number_format = "0.0000"
        ws3.cell(rr, 3, ev).number_format = "0.0000"
        for ci in range(1, 4):
            ws3.cell(rr, ci).border = bdr
    for col, w in [("A", 54), ("B", 22), ("C", 44)]:
        ws3.column_dimensions[col].width = w
    ws3.freeze_panes = "A5"

    # ---------------- TAB 4: Buffer_Burst_Deconv ----------------
    ws4 = wb.create_sheet("Buffer_Burst_Deconv")
    ws4["A1"] = "Step 3: Unbuffered Streaming Burst Breach & Excess Load Forecast (SAP-2027 Section 3.3)"
    ws4["A1"].font = title_f
    ws4["A2"] = "Method: Non-Minimum-Phase Causal Buffer Blind Deconvolution on 20,000 consecutive 15-min intervals"
    ws4["A2"].font = note_f

    style_hdr(ws4, 4, [1, 2, 3], ["Metric", "Value", "Notes"])
    s3_rows = [
        ("Conformed consecutive 15-min PRODUCTION intervals", c3["production_intervals"], f"{c3['shadow_replay_dropped']} SHADOW_REPLAY dropped; {c3['pre_aug_decicu_normalized']} pre-Aug deci-CU /10", "#,##0"),
        ("SQLite FINALIZED interval restatements applied", c3["restated_intervals_applied"], f"{c3['superseded_prelim_audits']} SUPERSEDED_PRELIM excluded", "#,##0"),
        ("Unbuffered burst breach probability P_burst (X > 405 CU)", s3["p_burst_exact"], "Primary free-h NMP Shifted-Gamma MLE", "0.00000"),
        ("Unbuffered expected excess E_burst_excess (CU)", s3["ex_burst_exact"], "E[max(0, X - 405.0)] per 15-min interval", "0.0000"),
        ("Recovered 4-tap causal ramp filter h_hat", str(s3["h_hat"]), f"Unit-sum; min-phase twin = {s3['h_min_phase']}", "@"),
        ("Buffered Y direct time-reversibility z (lag 1 / lag 2)", f"{s3['tr1_z']:+.1f} / {s3['tr2_z']:+.1f}", "Model-free proof of causal time-irreversibility (p < 1e-60)", "@"),
        ("Johnson-SU non-Gaussian LL gain over min-phase MA(3) (nats)", s3["ll_ng_gain"], f"Resid c3z: min-phase {s3['c3_min_z']:+.1f} vs NMP {s3['c3_prim_z']:+.1f}", "#,##0.0"),
    ]
    for offset, (lab, val, nt, fmt) in enumerate(s3_rows):
        r_i = 5 + offset
        ws4.cell(r_i, 1, lab).font = bold_f if r_i in (7, 8) else reg_f
        c_v = ws4.cell(r_i, 2, val)
        c_v.font = bold_f if r_i in (7, 8) else reg_f
        if fmt != "@":
            c_v.number_format = fmt
        ws4.cell(r_i, 3, nt).font = note_f
        for ci in range(1, 4):
            ws4.cell(r_i, ci).border = bdr

    ws4["A14"] = "16-Variant Non-Minimum-Phase Deconvolution Sensitivity Battery"
    ws4["A14"].font = sec_f
    style_hdr(ws4, 15, [1, 2, 3], ["Specification", "P_burst", "E_burst_excess (CU)"])
    for idx, v in enumerate(s3["variants"], 16):
        ws4.cell(idx, 1, v["name"]).font = reg_f
        ws4.cell(idx, 2, v["p_burst"]).number_format = "0.0000"
        ws4.cell(idx, 3, v["ex_burst"]).number_format = "0.000"
        for ci in range(1, 4):
            ws4.cell(idx, ci).border = bdr
    r_v_end3 = 15 + len(s3["variants"])
    ws4.cell(r_v_end3 + 2, 1, "Rejected Rivals (Buffered / Minimum-Phase / Over-Deconvolved)").font = sec_f
    style_hdr(ws4, r_v_end3 + 3, [1, 2, 3], ["Rival Estimator", "P_burst", "E_burst_excess (CU)"])
    riv3 = [
        ("Raw buffered series Y_t (no deconvolution)", s3["rivals"]["raw_y"]["p_burst"], s3["rivals"]["raw_y"]["ex_burst"]),
        ("Gaussian MA(3) parametric tail", s3["rivals"]["gauss_ma3"]["p_burst"], s3["rivals"]["gauss_ma3"]["ex_burst"]),
        ("Invertible minimum-phase MA(3) / ARIMA(0,0,3)", s3["rivals"]["min_phase_ma3"]["p_burst"], s3["rivals"]["min_phase_ma3"]["ex_burst"]),
        ("Causal AR(8) OLS whitening", s3["rivals"]["ar8_whiten"]["p_burst"], s3["rivals"]["ar8_whiten"]["ex_burst"]),
        ("Variance-matched Y rescaling", s3["rivals"]["var_matched_y"]["p_burst"], s3["rivals"]["var_matched_y"]["ex_burst"]),
        ("Mixed-phase factor (real root flipped only)", s3["rivals"]["mix1_real"]["p_burst"], s3["rivals"]["mix1_real"]["ex_burst"]),
        ("Mixed-phase factor (complex pair flipped only)", s3["rivals"]["mix2_cplx"]["p_burst"], s3["rivals"]["mix2_cplx"]["ex_burst"]),
        ("Uniform 4-tap [0.25]*4 Wiener inverse (over-deconv)", s3["rivals"]["unif4_wiener"]["p_burst"], s3["rivals"]["unif4_wiener"]["ex_burst"]),
    ]
    for offset, (nm, pv, ev) in enumerate(riv3):
        rr = r_v_end3 + 4 + offset
        ws4.cell(rr, 1, nm).font = reg_f
        ws4.cell(rr, 2, pv).number_format = "0.0000"
        ws4.cell(rr, 3, ev).number_format = "0.000"
        for ci in range(1, 4):
            ws4.cell(rr, ci).border = bdr
    for col, w in [("A", 56), ("B", 30), ("C", 48)]:
        ws4.column_dimensions[col].width = w
    ws4.freeze_panes = "A5"

    # ---------------- TAB 5: Policy_Tracks_Inputs ----------------
    ws5 = wb.create_sheet("Policy_Tracks_Inputs")
    ws5["A1"] = "SAP-2027 Ratified November 2026 Track Boundaries and Policy Constants"
    ws5["A1"].font = title_f
    ws5["A2"] = "Copied verbatim from deployment_tracks_2027.xlsx (Ratified_Nov2026); Provisional_Aug2026 excluded per SAP-2027 Section 1.3"
    ws5["A2"].font = note_f

    style_hdr(ws5, 5, [1, 2, 3, 4], ["Posture_Code", "Posture_Label", "Lower_Inclusive", "Upper_Exclusive"])
    for r_i, row in enumerate([
        ("CP-0", "Standard Compute", 0.00, tr["compute_lines"][0]),
        ("CP-1", "Burst-Elastic Compute", tr["compute_lines"][0], tr["compute_lines"][1]),
        ("CP-2", "Dedicated-Peak Compute", tr["compute_lines"][1], None),
    ], 6):
        for c_i, val in enumerate(row, 1):
            cell = ws5.cell(r_i, c_i, val)
            cell.font = reg_f
            cell.border = bdr
            if c_i in (3, 4) and val is not None:
                cell.number_format = "0.00"

    style_hdr(ws5, 12, [1, 2, 3, 4, 5, 6], ["Reserve_Code", "Reserve_Tier", "Exposure_Lower_AUD_M", "Exposure_Upper_AUD_M", "Funded_AUD_M", "Status"])
    for r_i, row in enumerate([
        ("RT-1", "Tier-1 Standard Reserve", 0.00, tr["reserve_lines"][0], tr["tier1_fund_m"], "AUTHORIZED"),
        ("RT-2", "Tier-2 Elevated SLA Reserve", tr["reserve_lines"][0], tr["reserve_lines"][1], tr["tier2_fund_m"], "AUTHORIZED"),
        ("RT-3", "Tier-3 Containment / Hold", tr["reserve_lines"][1], None, 0.00, "HELD_IN_CONTAINMENT"),
    ], 13):
        for c_i, val in enumerate(row, 1):
            cell = ws5.cell(r_i, c_i, val)
            cell.font = reg_f
            cell.border = bdr
            if c_i in (3, 4, 5) and val is not None:
                cell.number_format = "0.00"

    style_hdr(ws5, 19, [1, 2, 3], ["Ratified Policy Parameter", "Value", "Units / Clause"], fill=sub_fill, font=bold_f)
    for r_i, row in enumerate([
        ("Annual peak 15-minute clearing windows", tr["annual_windows"], "Windows / yr (SAP-2027 4.2)"),
        ("Unmitigated excess SLA penalty rate", tr["unit_penalty_m"], "AUD M per excess CU-window (AUD 8,900)"),
        ("Combined annual exposure multiplier", "=B20*B21", "AUD M per (P_stat * E_burst_excess)"),
        ("Stationary risk exceedance threshold c_risk", tr["c_risk"], "Risk index points (SAP-2027 3.2)"),
        ("Unbuffered streaming SLA burst ceiling c_burst", tr["c_burst"], "CU per 15-min interval (SAP-2027 3.3)"),
    ], 20):
        for c_i, val in enumerate(row, 1):
            cell = ws5.cell(r_i, c_i, val)
            cell.font = reg_f
            cell.border = bdr
            if c_i == 2:
                if val == tr["unit_penalty_m"]:
                    cell.number_format = "0.0000"
                elif isinstance(val, int):
                    cell.number_format = "#,##0"
                else:
                    cell.number_format = "0.00"
    cache["Policy_Tracks_Inputs"] = {"B22": tr["exposure_mult_m"]}
    for col, w in [("A", 42), ("B", 28), ("C", 38), ("D", 22), ("E", 18), ("F", 24)]:
        ws5.column_dimensions[col].width = w
    ws5.freeze_panes = "A6"

    # ---------------- TAB 6: Data_Audit_Notes ----------------
    ws6 = wb.create_sheet("Data_Audit_Notes")
    ws6["A1"] = "2026 Archive Conformation Ledger & Governance Exclusions"
    ws6["A1"].font = title_f
    style_hdr(ws6, 3, [1, 2, 3], ["Archive / Document", "Conformed Scope / Action", "SAP-2027 Clause"])
    notes = [
        ("pipeline_cycle_profiles_2026.csv + pipeline_registry_2026.tsv", f"{c1['completed_runs']:,} COMPLETED latest-revision runs ({c1['conformed_profile_rows']:,} rows); {c1['aborted_runs']} ABORTED and {c1['superseded_revisions']} SUPERSEDED excluded", "SAP-2027 2.1"),
        ("adaptive_risk_monitor_2026.csv + clearing_stream_registry_2026.json", f"{c2['active_production_streams']:,} ACTIVE_PRODUCTION streams ({c2['conformed_active_events']:,} unique events); {c2['excluded_streams']} non-active streams ({c2['excluded_stream_rows']} rows) and {c2['duplicate_retransmissions_dropped']} duplicate retransmissions excluded", "SAP-2027 2.2"),
        ("buffered_settlement_load_2026.csv + clearing_buffer_audit_2026.sqlite", f"{c3['production_intervals']:,} consecutive 15-min PRODUCTION intervals; {c3['shadow_replay_dropped']} SHADOW_REPLAY excluded; {c3['pre_aug_decicu_normalized']:,} pre-Aug deci-CU rows /10; {c3['restated_intervals_applied']} FINALIZED SQLite restatements applied ({c3['superseded_prelim_audits']} SUPERSEDED_PRELIM dropped)", "SAP-2027 2.3"),
        ("deployment_tracks_2027.xlsx", "Ratified_Nov2026 applied exclusively; archived Provisional_Aug2026 excluded", "SAP-2027 1.3"),
        ("meridian8_2025_postmortem.pdf", "Excluded (prior-generation 2025 retrospective context only)", "SAP-2027 1.2"),
        ("compute_vendor_tariffs_2026.xlsx", "Excluded (commercial procurement rate cards outside calibration authority)", "SAP-2027 1.2"),
        ("support_ticket_queue_2026.csv", "Excluded (general operational helpdesk queue log)", "SAP-2027 1.2"),
    ]
    for r_i, (a, b, c) in enumerate(notes, 4):
        ws6.cell(r_i, 1, a).font = bold_f
        ws6.cell(r_i, 2, b).font = reg_f
        ws6.cell(r_i, 3, c).font = reg_f
        for ci in range(1, 4):
            ws6.cell(r_i, ci).border = bdr
    for col, w in [("A", 54), ("B", 88), ("C", 18)]:
        ws6.column_dimensions[col].width = w
    ws6.freeze_panes = "A4"

    xlsx_path = Path(golden_dir) / "yarra_2027_meridian9_forecast.xlsx"
    wb.save(str(xlsx_path))
    _inject_cached_values(xlsx_path, cache)
    ts = GOLDEN_TIMESTAMPS["yarra_2027_meridian9_forecast.xlsx"]
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Cynthia Roth",
        last_by="Cynthia Roth",
        created=(ts - dt.timedelta(hours=2, minutes=14)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="MERIDIAN-9 2027 Statistical Assurance Forecast Workbook",
        excel=True,
        company="Yarra Predictive Systems Pty Ltd",
    )
    return xlsx_path


def build_goldens(task_dir, figs):
    task_dir = Path(task_dir)
    gdir = task_dir / "golden"
    gdir.mkdir(parents=True, exist_ok=True)
    for old in list(gdir.iterdir()):
        if old.is_file():
            old.unlink()
    write_mandate_json(gdir, figs)
    write_forecast_xlsx(gdir, figs)
    postprocess.own_mtimes(str(gdir), GOLDEN_TIMESTAMPS)
    postprocess.zip_folder(str(gdir), str(task_dir / "golden.zip"), zone="Australia/Melbourne")
    return gdir


if __name__ == "__main__":
    td = Path(__file__).resolve().parent.parent
    figs = json.loads((td / "generator" / "figures.json").read_text(encoding="utf-8"))
    build_goldens(td, figs)
    print("Built golden deliverables and golden.zip")
