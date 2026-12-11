#!/usr/bin/env python3
"""task39/generator/deliver.py: Build the two requested golden deliverables under task39/golden/
strictly from generator/figures.json, polished for golden-realism and passed through
postprocess.py (normalize_ooxml, normalize_pptx, own_mtimes; PNG charts with Software=None):
  1. rijnveld_lcr_stress_workbook_2027.xlsx
  2. rijnveld_alco_liquidity_briefing_2027.pptx
"""
import io
import json
import os
import shutil
import sys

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
BOOKS = WD.BOOKS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    tint_hi = PatternFill("solid", fgColor="FDEBD0")
    tint_mid = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med_top = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med_top, bottom=med_top)

    def _style_table(ws, start_row, headers, rows, widths, num_fmts=None, hi_rows=None, total_last=False):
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
            fill = tot_fill if is_tot else (tint_hi if is_hi else (zebra if idx % 2 == 1 else None))
            for ci, val in enumerate(row, start=1):
                c = ws.cell(ri, ci, val)
                c.font = f_bold if (is_tot or (is_hi and ci in (1, len(headers) - 1, len(headers)))) else f_body
                if fill:
                    c.fill = fill
                c.border = bdr_tot if is_tot else bdr
                if ci in num_fmts:
                    c.number_format = num_fmts[ci]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
        ws.freeze_panes = f"A{start_row + 1}"

    # --- Sheet 1: Executive_Summary (live formulas linking to channel tabs) ---
    ws0 = wb.active
    ws0.title = "Executive_Summary"
    ws0["A1"] = "Rijnveld Spaar- en Handelsbank N.V. | January 2027 Severe-Stress Liquidity & HQLA Tranche Sizing (ALCO-LCR-2027)"
    ws0["A1"].font = f_title
    ws0["A2"] = (
        "Funding Call: Pre-fund EUR 200 million across 8 standby EUR 25 million HQLA liquidity tranches for January 2027 "
        "severe stress under ALCO-LCR-2027 (2 each for EHV-BRAB and GRO-NOOR; 1 each for ARN-GELD, MST-LIMB, RTM-RIJN, "
        "and UTR-MIDD; 0 for ZWO-OVER), rather than the 5 tranches (EUR 125 million) indicated by separate-file ALM shortcuts."
    )
    ws0["A2"].font = f_call
    ws0["A2"].fill = tint_mid
    ws0.merge_cells("A2:J2")
    ws0.row_dimensions[2].height = 30
    ws0["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    sum_headers = [
        "Book ID", "Regional Book",
        "Ch1: Sight Outflow (EUR M)", "Ch2: Corp Op + RCF (EUR M)", "Ch3: Retail Term (EUR M)",
        "Total 30d Outflow (EUR M)", "Baseline Reserve (EUR M)", "Shortfall Above Reserve (EUR M)",
        "Standby Tranches (EUR 25M)", "Standby Funding (EUR M)",
    ]
    sum_rows = []
    hi_idx = set()
    for idx, rec in enumerate(fig["book_table"]):
        r_excel = 5 + idx
        if rec["standby_tranches"] == 2:
            hi_idx.add(idx)
        sum_rows.append([
            rec["book_id"],
            rec["book_name"],
            f"=Ch1_Sight_Deposits!C{r_excel}",
            f"=Ch2_Corp_Op_RCF!C{r_excel}",
            f"=Ch3_Retail_Term!C{r_excel}",
            f"=SUM(C{r_excel}:E{r_excel})",
            rec["baseline_reserve_eur_m"],
            f"=MAX(0,F{r_excel}-G{r_excel})",
            f"=IF(H{r_excel}<=0,0,MIN(2,ROUNDUP(H{r_excel}/25,0)))",
            f"=I{r_excel}*25",
        ])
    sum_rows.append([
        "TOTAL", "All Seven Dutch Regional Books",
        "=SUM(C5:C11)", "=SUM(D5:D11)", "=SUM(E5:E11)",
        "=SUM(F5:F11)", "=SUM(G5:G11)", "=SUM(H5:H11)", "=SUM(I5:I11)", "=SUM(J5:J11)",
    ])
    _style_table(
        ws0, 4, sum_headers, sum_rows,
        [12, 22, 16, 16, 16, 17, 16, 18, 16, 16],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.0", 8: "#,##0.00", 9: "0", 10: "#,##0.0"},
        hi_rows=hi_idx, total_last=True,
    )
    ws0["A14"] = (
        f"Notes: Figures computed from closed 2022 to 2026 archives as of 31 December 2026 under ALCO-LCR-2027 (APPROVED_2027 reserves; "
        f"cap 2 tranches per book). Thinnest regional threshold margin is {fig['min_book_margin_eur_m']:.2f} EUR M (MST-LIMB), "
        f"or {fig['min_book_margin_to_spread_ratio']:.2f}x maximum 24-variant spread; 24/24 multi-family variants file 8 tranches / EUR 200M."
    )
    ws0["A14"].font = f_note

    # --- Sheet 2: Ch1_Sight_Deposits ---
    ws1 = wb.create_sheet("Ch1_Sight_Deposits")
    ws1["A1"] = "Independent Step 1: January 2027 30-Day Severe-Stress Sight-Deposit Net Outflow (EUR M)"
    ws1["A1"].font = f_title
    ws1["A2"] = (
        f"Pod-level ARX(1) + lag 1-6 wholesale-sweep distributed lag (Ridge 0.5). Book-level own ARX(1) R^2: "
        f"{fig['step1_diag']['own_arx_r2_range'][0]:.3f}-{fig['step1_diag']['own_arx_r2_range'][1]:.3f} "
        f"(pod-level {fig['step1_diag']['pod_own_arx_r2_range'][0]:.3f}-{fig['step1_diag']['pod_own_arx_r2_range'][1]:.3f}); "
        f"max same-day |r| = {fig['step1_diag']['max_same_day_abs_r']:.4f}; "
        f"book-level min coupled lag-3 Granger t = {fig['step1_diag']['min_coupled_fwd_lag3_t']:.2f}."
    )
    ws1["A2"].font = f_note
    c1_rows = []
    for rec in fig["book_table"]:
        b = rec["book_id"]
        c1_rows.append([
            b, rec["book_name"], rec["ch1_sight_eur_m"],
            rec["ch1_band"][0], rec["ch1_band"][1],
            fig["routes"]["reflex"]["ch1"][b],
            fig["routes"]["ofs_S1"]["ch1"][b],
            round(rec["ch1_sight_eur_m"] - fig["routes"]["reflex"]["ch1"][b], 2),
        ])
    _style_table(
        ws1, 4,
        ["Book ID", "Regional Book", "Golden Ch1 (EUR M)", "Band Low (EUR M)", "Band High (EUR M)",
         "Own-ARX Reflex (EUR M)", "Pooled-W Shortcut (EUR M)", "Contagion Shift vs Reflex"],
        c1_rows, [12, 22, 16, 15, 15, 18, 20, 20],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "+#,##0.00;-#,##0.00;0.00"},
        hi_rows={0, 1},
    )
    ws1["A14"] = "Lag-3 Wholesale Desk to Regional Sight-Deposit Residual t-Statistics (2022 to 2026)"
    ws1["A14"].font = f_bold
    t_rows = []
    for b in BOOKS:
        t_rows.append([b] + [fig["step1_diag"]["fwd_lag3_t_grid"][b][d] for d in WD.DESKS])
    _style_table(
        ws1, 15, ["Book ID"] + WD.DESKS, t_rows, [12] + [16] * 6,
        num_fmts={i: "0.00" for i in range(2, 8)},
    )

    # --- Sheet 3: Ch2_Corp_Op_RCF ---
    ws2 = wb.create_sheet("Ch2_Corp_Op_RCF")
    ws2["A1"] = "Independent Step 2: January 2027 Corporate Operational & Committed RCF 4-Week External Cash Outflow (EUR M)"
    ws2["A1"].font = f_title
    ws2["A2"] = (
        f"Coupled draw-and-park stock-flow reservoir profile-OLS projected from 31 Dec 2026 balance sheet "
        f"(ExternalOutflow = dU - dD). Separate Basel operational R^2: {fig['step2_diag']['sep_dep_r2_range'][0]:.3f}-"
        f"{fig['step2_diag']['sep_dep_r2_range'][1]:.3f}; RCF R^2: {fig['step2_diag']['sep_rcf_r2_range'][0]:.3f}-"
        f"{fig['step2_diag']['sep_rcf_r2_range'][1]:.3f}."
    )
    ws2["A2"].font = f_note
    c2_rows = []
    for rec in fig["book_table"]:
        b = rec["book_id"]
        p2 = fig["step2_params"][b]
        c2_rows.append([
            b, rec["book_name"], rec["ch2_corp_rcf_eur_m"],
            rec["ch2_band"][0], rec["ch2_band"][1],
            p2["d0_dec26"], p2["h0_dec26"], p2["phi"], p2["delta"], p2["beta"],
            fig["routes"]["reflex"]["ch2"][b], fig["routes"]["ofs_S2"]["ch2"][b],
        ])
    _style_table(
        ws2, 4,
        ["Book ID", "Regional Book", "Golden Ch2 (EUR M)", "Band Low", "Band High",
         "Dec-26 Op Dep (EUR M)", "Dec-26 RCF Headroom", "Park Share phi", "Decay delta/wk",
         "Core Drain beta", "Separate Reflex (EUR M)", "Direct dU-dD Shortcut"],
        c2_rows, [12, 20, 15, 11, 11, 17, 17, 13, 13, 14, 18, 18],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "0.000", 9: "0.00", 10: "0.0000", 11: "#,##0.00", 12: "#,##0.00"},
        hi_rows={2, 3},
    )

    # --- Sheet 4: Ch3_Retail_Term ---
    ws3 = wb.create_sheet("Ch3_Retail_Term")
    ws3["A1"] = "Independent Step 3: January 2027 Retail Fixed-Term Deposit Severe-Stress Net Outflow (EUR M)"
    ws3["A1"].font = f_title
    ws3["A2"] = (
        f"Binomial logit non-rollover & early-break gross outflow minus off-balance-sheet stopped-customer recency-decaying "
        f"re-entry hazard (tau=1..48m). Empirical tau=1-3m vs 12-24m return-rate ratio: "
        f"{fig['step3_diag']['recency_rate_ratio_1_3_vs_12_24'][0]:.2f}x to {fig['step3_diag']['recency_rate_ratio_1_3_vs_12_24'][1]:.2f}x."
    )
    ws3["A2"].font = f_note
    c3_rows = []
    for rec in fig["book_table"]:
        b = rec["book_id"]
        d3 = fig["step3_book_details"][b]
        c3_rows.append([
            b, rec["book_name"], rec["ch3_retail_term_eur_m"],
            rec["ch3_band"][0], rec["ch3_band"][1],
            d3["mat_jan27_eur_m"], d3["gross_outflow_eur_m"], d3["ret_inflow_gold_eur_m"],
            d3["fresh_pool_1_3m_cnt"], d3["stale_pool_12_48m_cnt"], d3["fresh_vs_stale_rate_ratio"],
            fig["routes"]["reflex"]["ch3"][b], fig["routes"]["ofs_S3"]["ch3"][b],
        ])
    _style_table(
        ws3, 4,
        ["Book ID", "Regional Book", "Golden Ch3 (EUR M)", "Band Low", "Band High",
         "Jan-27 Maturing (EUR M)", "Gross Outflow (EUR M)", "Returning Inflow (EUR M)",
         "Fresh Exits 1-3m", "Stale Exits 12-48m", "Fresh/Stale Ratio",
         "Active-Bal Reflex (EUR M)", "Flat Stopped Shortcut"],
        c3_rows, [12, 20, 15, 11, 11, 16, 16, 16, 14, 15, 14, 18, 18],
        num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.0", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0", 10: "#,##0", 11: "0.00", 12: "#,##0.00", 13: "#,##0.00"},
        hi_rows={4, 5},
    )

    # --- Sheet 5: Archive_Falsification ---
    ws4 = wb.create_sheet("Archive_Falsification")
    ws4["A1"] = "Closed-Archive Out-of-Time Accuracy Checks F1, F2, and F3 (ALCO-LCR-2027 Section 4.1)"
    ws4["A1"].font = f_title
    fal = fig["falsification"]
    f_rows = [
        ["Golden (coupled multi-archive dynamic models)", fal["F1"]["golden"], fal["F2"]["golden"], fal["F3"]["golden"], fal["composite"]["golden"], "PASS (lowest MAE on all 3)"],
        ["Reflex (standard single-file ALM shortcuts)", fal["F1"]["reflex"], fal["F2"]["reflex"], fal["F3"]["reflex"], fal["composite"]["reflex"], f"REFUTED ({fal['composite']['reflex']/fal['composite']['golden']:.1f}x worse)"],
        ["Rigorous single-file (AR5+lag0, lag-S, seasonal)", fal["F1"]["rigorous"], fal["F2"]["rigorous"], fal["F3"]["rigorous"], fal["composite"]["rigorous"], f"REFUTED ({fal['composite']['rigorous']/fal['composite']['golden']:.1f}x worse)"],
        ["Direct raw stress-period averages", fal["F1"]["direct"], fal["F2"]["direct"], fal["F3"]["direct"], fal["composite"]["direct"], f"REFUTED ({fal['composite']['direct']/fal['composite']['golden']:.1f}x worse)"],
        ["One-fact shortcuts (pooled W / direct dU-dD / flat stop)", fal["F1"]["ofs_S1"], fal["F2"]["ofs_S2"], fal["F3"]["ofs_S3"], fal["composite"]["ofs_all"], f"REFUTED ({fal['composite']['ofs_all']/fal['composite']['golden']:.1f}x worse)"],
        ["Cutoff stress filters (CDS>=0.8, S>=1.0, tau<=3)", fal["F1"]["cutoff"], fal["F2"]["cutoff"], fal["F3"]["cutoff"], fal["composite"]["cutoff"], f"REFUTED ({fal['composite']['cutoff']/fal['composite']['golden']:.1f}x worse)"],
        ["Generous over-correction", fal["F1"]["generous"], fal["F2"]["generous"], fal["F3"]["generous"], fal["composite"]["generous"], f"REFUTED ({fal['composite']['generous']/fal['composite']['golden']:.1f}x worse)"],
    ]
    _style_table(
        ws4, 3,
        ["Model Family / Route", "F1: 2026 Burst Wave MAE", "F2: Calm-Week Burn-Off MAE",
         "F3: 2026 Q4 Placements MAE", "Composite MAE (EUR M)", "ALCO Sec 4.1 Verdict"],
        f_rows, [44, 22, 23, 23, 20, 26],
        num_fmts={2: "0.0000", 3: "0.0000", 4: "0.0000", 5: "0.0000"},
        hi_rows={0},
    )

    # --- Sheet 6: Variant_Sensitivity ---
    ws5 = wb.create_sheet("Variant_Sensitivity")
    ws5["A1"] = "Multi-Family Estimator Variant Battery (24/24 Cartesian Combinations Hold Exact 8-Tranche Call)"
    ws5["A1"].font = f_title
    vb_rows = []
    for item in fig["single_step_variants"]:
        vb_rows.append([item["step"].upper(), item["name"]] + [item["values"][b] for b in BOOKS])
    _style_table(
        ws5, 3, ["Step", "Estimator Variant"] + BOOKS, vb_rows,
        [10, 26] + [12] * len(BOOKS),
        num_fmts={i: "#,##0.00" for i in range(3, 3 + len(BOOKS))},
    )

    # --- Sheet 7: Rival_Routes_Audit ---
    ws6 = wb.create_sheet("Rival_Routes_Audit")
    ws6["A1"] = "Rival and Shortcut Route Audit (Total 30-Day Outflows in EUR M and Tranche Allocation)"
    ws6["A1"].font = f_title
    rr_rows = []
    for rkey, rlabel in [
        ("golden", "Golden (all 3 dynamic channels)"),
        ("S1_dropped", "Drop Step 1 alone (own-pod ARX)"),
        ("S2_dropped", "Drop Step 2 alone (separate Basel)"),
        ("S3_dropped", "Drop Step 3 alone (active-bal retail)"),
        ("reflex", "Reflex route (all 3 standard ALM)"),
        ("rigorous", "Rigorous single-file standard"),
        ("direct", "Direct raw historical stress means"),
        ("cutoff", "Threshold cutoff filters"),
        ("generous", "Generous over-correction"),
        ("ofs_S1", "One-fact Step 1 (pooled wholesale lag)"),
        ("ofs_S2", "One-fact Step 2 (direct dU-dD reg)"),
        ("ofs_S3", "One-fact Step 3 (flat ever-stopped)"),
    ]:
        rd = fig["routes"][rkey]
        rr_rows.append([rlabel, rd["total_tranches"], rd["total_funding_eur_m"]] + [rd["total"][b] for b in BOOKS])
    _style_table(
        ws6, 3, ["Route", "Tranches", "Funding (EUR M)"] + BOOKS, rr_rows,
        [38, 11, 16] + [12] * len(BOOKS),
        num_fmts={2: "0", 3: "#,##0.0", **{i: "#,##0.00" for i in range(4, 4 + len(BOOKS))}},
        hi_rows={0},
    )

    # --- Sheet 8: Filing_Conventions ---
    ws7 = wb.create_sheet("Filing_Conventions")
    ws7["A1"] = "ALCO-LCR-2027 Filing Conventions, Exclusions, and Archive Reconciliation Controls"
    ws7["A1"].font = f_title
    r1 = fig["r1_controls"]
    conv_rows = [
        ["Reporting close and compilation", "31 December 2026 closed core-banking archives; risk workbook compiled 9 January 2027 (as-of 8 January 2027)"],
        ["Governing standard & supersession", "ALCO-LCR-2027 APPROVED_2027 baseline Level-1 HQLA reserves (total EUR 535.0M) and 2-tranche regional collateral cap supersede DRAFT_2026"],
        ["Scope exclusions (Sec 1.2 & 3.3)", "Excluded residential mortgage prepayments, branch IFRS 16 leases, Treasury IT budget, and brand-new retail customer placements (NEW_TO_BANK_PLACEMENT)"],
        ["Channel 1 archive conformance", f"Deduplicated {r1['sight_unique_rows']:,} regional sight pod-days (EUR k -> EUR M, legacy aliases mapped, mixed dates normalized) and {r1['wholesale_unique_rows']:,} wholesale desk-days"],
        ["Channel 2 archive conformance", f"Stacked 2022-2024 legacy treasury (EUR k) and 2025-2026 SAP ALM (EUR M) across 6 sectors into {r1['corp_op_unique_book_weeks']:,} book-weeks paired with {r1['rcf_unique_rows']:,} weekly RCF rows and Dec-2026 closing sheet"],
        ["Channel 3 archive conformance", f"Deduplicated {r1['retail_events_unique']:,} customer lifecycle events reconciled to monthly summaries and {r1['retail_active_rows']:,} active Dec-2026 retail fixed-term tranche contracts"],
        ["Deterministic reproducibility", "Closed-form Ridge/OLS, profile-OLS, and binomial IRLS estimators (zero Monte Carlo variance); all 24 Cartesian variants and 6 +/-20% forcing perturbations hold 8 tranches / EUR 200M"],
    ]
    _style_table(ws7, 3, ["Control Area", "Applied ALCO-LCR-2027 Basis"], conv_rows, [32, 98])

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)

    # Inject exact cached <v> values into Executive_Summary formula cells so data_only=True readers
    # see every computed number immediately while Excel/Calc retain live formulas.
    import re as _re
    import zipfile as _zf
    cached = {}
    t_c1 = t_c2 = t_c3 = t_tot = t_res = t_sf = t_tr = t_fd = 0.0
    for idx, rec in enumerate(fig["book_table"]):
        r_e = 5 + idx
        c1, c2, c3 = rec["ch1_sight_eur_m"], rec["ch2_corp_rcf_eur_m"], rec["ch3_retail_term_eur_m"]
        tot_v = round(c1 + c2 + c3, 2)
        res_v = rec["baseline_reserve_eur_m"]
        sf_v = round(max(0.0, tot_v - res_v), 2)
        tr_v = rec["standby_tranches"]
        fd_v = rec["standby_funding_eur_m"]
        cached[f"C{r_e}"] = f"{c1:.2f}"
        cached[f"D{r_e}"] = f"{c2:.2f}"
        cached[f"E{r_e}"] = f"{c3:.2f}"
        cached[f"F{r_e}"] = f"{tot_v:.2f}"
        cached[f"H{r_e}"] = f"{sf_v:.2f}"
        cached[f"I{r_e}"] = str(tr_v)
        cached[f"J{r_e}"] = f"{fd_v:.1f}"
        t_c1 += c1; t_c2 += c2; t_c3 += c3; t_tot += tot_v; t_res += res_v; t_sf += sf_v; t_tr += tr_v; t_fd += fd_v
    cached.update({
        "C12": f"{t_c1:.2f}", "D12": f"{t_c2:.2f}", "E12": f"{t_c3:.2f}", "F12": f"{t_tot:.2f}",
        "G12": f"{t_res:.1f}", "H12": f"{t_sf:.2f}", "I12": str(int(round(t_tr))), "J12": f"{t_fd:.1f}",
    })
    with _zf.ZipFile(out_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm == "xl/worksheets/sheet1.xml":
            s = data.decode("utf-8")
            for cref, val in cached.items():
                s = _re.sub(
                    rf'(<c r="{cref}"[^>]*><f>[^<]*</f>)(?:<v>[^<]*</v>)?(</c>)',
                    rf'\g<1><v>{val}</v>\g<2>',
                    s,
                )
            data = s.encode("utf-8")
        new_items.append((nm, data))
    with _zf.ZipFile(out_path, "w") as zout:
        for nm, data in new_items:
            zout.writestr(nm, data)

    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["alm_head"][0],
        last_by=WD.PERSONAS["cro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Rijnveld January 2027 Severe-Stress Liquidity and HQLA Tranche Sizing Workbook",
        excel=True,
        company=WD.ORG_NAME,
    )
    return out_path


def _make_regional_stack_png(fig):
    """Stacked regional outflow chart vs baseline reserves and +EUR 25M / +EUR 50M tranche lines."""
    rows = sorted(fig["book_table"], key=lambda x: x["total_outflow_eur_m"])
    books = [r["book_id"] for r in rows]
    c1 = np.array([r["ch1_sight_eur_m"] for r in rows])
    c2 = np.array([r["ch2_corp_rcf_eur_m"] for r in rows])
    c3 = np.array([r["ch3_retail_term_eur_m"] for r in rows])
    res = np.array([r["baseline_reserve_eur_m"] for r in rows])
    tot = c1 + c2 + c3
    trs = [r["standby_tranches"] for r in rows]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(8.8, 4.35), dpi=180)
    y = np.arange(len(books))
    ax.barh(y, c1, height=0.56, color="#1B365D", label="Ch1: Sight Deposits")
    ax.barh(y, c2, left=c1, height=0.56, color="#C85A32", label="Ch2: Corp Op + RCF")
    ax.barh(y, c3, left=c1 + c2, height=0.56, color="#2A7B88", label="Ch3: Retail Fixed-Term")

    # Plot each book's baseline reserve marker and +25M (tranche 2) marker cleanly
    for yi, (rv, tv, tr) in enumerate(zip(res, tot, trs)):
        ax.plot([rv, rv], [yi - 0.34, yi + 0.34], color="#111827", linewidth=2.0, zorder=5,
                label="Baseline HQLA Reserve" if yi == 0 else None)
        ax.plot([rv + 25.0, rv + 25.0], [yi - 0.30, yi + 0.30], color="#B91C1C", linestyle="--", linewidth=1.4, zorder=5,
                label="Reserve + EUR 25M (2-Tranche Line)" if yi == 0 else None)
        tag = f"  [{tr} Tr / EUR {tr*25}M]" if tr > 0 else "  [0 Tr]"
        ax.text(max(tv, rv) + 1.8, yi, f"EUR {tv:.2f}M{tag}", va="center", fontsize=8.5,
                fontweight="bold" if tr == 2 else "normal", color="#1B365D" if tr > 0 else "#475569")

    ax.set_yticks(y)
    ax.set_yticklabels(books, fontsize=9.5, fontweight="bold")
    ax.set_xlim(0, 148)
    ax.set_xlabel("Projected January 2027 30-Day Severe-Stress Net Cash Outflow (EUR millions)", fontsize=9.2)
    ax.set_title(
        "Six of Seven Regional Books Exceed Baseline HQLA Reserves, Requiring 8 Tranches (EUR 200M)",
        fontsize=10.2, fontweight="bold", pad=10, color="#1B365D",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.6)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_rival_comparison_png(fig):
    """Side-by-side comparison of funding call (EUR M) and out-of-time F1-F3 composite MAE across routes."""
    keys = ["golden", "reflex", "rigorous", "direct", "cutoff", "generous"]
    labels = ["Golden\n(Coupled)", "Reflex\n(Single-File)", "Rigorous\n(Single-File)", "Direct\n(Raw Stress)", "Cutoff\n(Filtered)", "Generous\n(Over-Corr)"]
    fund = [fig["routes"][k]["total_funding_eur_m"] for k in keys]
    mae = [fig["falsification"]["composite"][k] for k in keys]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 3.8), dpi=180)
    x = np.arange(len(keys))
    cols = ["#1B365D"] + ["#94A3B8"] * 5

    b1 = ax1.bar(x, fund, width=0.58, color=cols)
    ax1.axhline(200.0, color="#1B365D", linestyle="--", linewidth=1.1, alpha=0.7)
    for rect, val in zip(b1, fund):
        ax1.text(rect.get_x() + rect.get_width() / 2, val + 6, f"EUR {val:.0f}M\n({int(val//25)} tr)",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=7.6)
    ax1.set_ylim(0, 355)
    ax1.set_ylabel("Standby HQLA Funding (EUR M)", fontsize=8.8)
    ax1.set_title("2027 Standby Funding Call by Route", fontsize=9.6, fontweight="bold", color="#1B365D")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    cols2 = ["#2A7B88"] + ["#C85A32"] * 5
    b2 = ax2.bar(x, mae, width=0.58, color=cols2)
    for rect, val in zip(b2, mae):
        ax2.text(rect.get_x() + rect.get_width() / 2, val + 0.25, f"{val:.2f}",
                 ha="center", va="bottom", fontsize=8.0, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=7.6)
    ax2.set_ylim(0, max(mae) * 1.18)
    ax2.set_ylabel("Composite Out-of-Time MAE (EUR M)", fontsize=8.8)
    ax2.set_title("Closed-Archive Falsification Error (F1-F3)", fontsize=9.6, fontweight="bold", color="#1B365D")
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
    ACCENT = RGBColor(0xC8, 0x5A, 0x32)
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
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = NAVY
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.05), Inches(12.2), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Rijnveld Spaar- en Handelsbank N.V.  |  ALCO-LCR-2027 Liquidity Review  |  Books Close 31 Dec 2026  |  Slide {snum} of 6"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _bullets(slide, left, top, width, height, items, pt=13.5):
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

    # Slide 1: Funding Call + Regional Stacked Chart
    s1 = prs.slides.add_slide(blank)
    _header(s1, "Pre-Fund EUR 200M Across 8 Standby HQLA Tranches for January 2027 Severe Stress", 1)
    _bullets(s1, 0.55, 1.15, 12.2, 0.95, [
        "ALCO Funding Call: Pre-fund EUR 200 million across 8 discrete EUR 25 million standby HQLA liquidity tranches "
        "under ALCO-LCR-2027 (2 each for EHV-BRAB and GRO-NOOR; 1 each for ARN-GELD, MST-LIMB, RTM-RIJN, and UTR-MIDD; "
        "0 for ZWO-OVER), rejecting the 5-tranche (EUR 125 million) separate-file ALM shortcut.",
    ], pt=13.2)
    s1.shapes.add_picture(_make_regional_stack_png(fig), Inches(1.05), Inches(2.15), width=Inches(11.1))

    # Slide 2: Channel 1
    s2 = prs.slides.add_slide(blank)
    d1 = fig["step1_diag"]
    _header(s2, f"Channel 1: Lagged Wholesale Contagion Lifts EHV-BRAB to EUR {g1['EHV-BRAB']:.2f}M and ARN-GELD to EUR {g1['ARN-GELD']:.2f}M", 2)
    _bullets(s2, 0.55, 1.30, 12.2, 5.4, [
        f"Cross-desk timing structure: Same-day residual correlation between regional sight pods and national wholesale sweep desks stays near zero (max |r| = {d1['max_same_day_abs_r']:.4f}; book-level own ARX(1) R^2 = {d1['own_arx_r2_range'][0]:.3f} to {d1['own_arx_r2_range'][1]:.3f}, pod-level {d1['pod_own_arx_r2_range'][0]:.3f} to {d1['pod_own_arx_r2_range'][1]:.3f}), whereas business-day lag 2 to 5 wholesale sweeps transmit forcefully into coupled regional books (book-level min lag-3 Granger t = {d1['min_coupled_fwd_lag3_t']:.2f}; zero reverse lag-3 causality, max |r| = {d1['max_rev_lag3_abs_r']:.4f}).",
        "2027 scenario shift: ALCO's January 2027 stress concentrates institutional sweeps in HighTech, Agro, Energy, and CrossBorder desks (driving EHV-BRAB and ARN-GELD) while Maritime and Municipal sweeps stay subdued (easing RTM-RIJN and UTR-MIDD).",
        f"Out-of-time 2026 burst check (F1): Pod-level ARX(1) + lag 1-6 distributed lag achieves Day +2..+6 MAE of EUR {fal['F1']['golden']:.4f}M vs EUR {fal['F1']['reflex']:.4f}M on own-pod ARX (4.3x better) and EUR {fal['F1']['ofs_S1']:.4f}M on pooled total wholesale sweeps.",
        f"Channel 1 outflows (EUR M): EHV-BRAB {g1['EHV-BRAB']:.2f} ({b1['EHV-BRAB'][0]:.2f}-{b1['EHV-BRAB'][1]:.2f}), ARN-GELD {g1['ARN-GELD']:.2f} ({b1['ARN-GELD'][0]:.2f}-{b1['ARN-GELD'][1]:.2f}), GRO-NOOR {g1['GRO-NOOR']:.2f}, MST-LIMB {g1['MST-LIMB']:.2f}, RTM-RIJN {g1['RTM-RIJN']:.2f}, UTR-MIDD {g1['UTR-MIDD']:.2f}, ZWO-OVER {g1['ZWO-OVER']:.2f}.",
        f"Shortcut failure: Own-pod ARX drops EHV-BRAB to EUR {rt['reflex']['ch1']['EHV-BRAB']:.2f}M and ARN-GELD to EUR {rt['reflex']['ch1']['ARN-GELD']:.2f}M while inflating RTM-RIJN to EUR {rt['reflex']['ch1']['RTM-RIJN']:.2f}M, flipping three regional books.",
    ])

    # Slide 3: Channel 2
    s3 = prs.slides.add_slide(blank)
    p2_gro, p2_utr = fig["step2_params"]["GRO-NOOR"], fig["step2_params"]["UTR-MIDD"]
    _header(s3, f"Channel 2: RCF Draw-and-Park Reservoir Shifts GRO-NOOR to EUR {g2['GRO-NOOR']:.2f}M and UTR-MIDD to EUR {g2['UTR-MIDD']:.2f}M", 3)
    _bullets(s3, 0.55, 1.30, 12.2, 5.4, [
        f"Balance-sheet coupling: Across 260 weeks (2022 to 2026), corporate RCF drawdowns temporarily park inside Rijnveld operational current accounts (phi = {p2_gro['phi']:.2f} on GRO-NOOR, {p2_utr['phi']:.2f} on UTR-MIDD) and drain externally at delta = {p2_gro['delta']:.2f}-{p2_utr['delta']:.2f}/week, masking true organic operational run-off whenever RCF headroom was large.",
        f"Year-end headroom divergence: Between Q4 2026 renewals and 31 December 2026, undrawn RCF headroom contracted on GRO-NOOR to EUR {p2_gro['h0_dec26']:.0f}M (removing the historical parked-cash offset) while expanding on UTR-MIDD to EUR {p2_utr['h0_dec26']:.0f}M (increasing retained draw proceeds).",
        f"Out-of-time calm-week burn-off check (F2): Coupled reservoir profile-OLS achieves MAE EUR {fal['F2']['golden']:.4f}M vs EUR {fal['F2']['reflex']:.4f}M on separate Basel regressions (4.5x better) and EUR {fal['F2']['ofs_S2']:.4f}M on direct dU-dD stress regression.",
        f"Channel 2 outflows (EUR M): GRO-NOOR {g2['GRO-NOOR']:.2f} ({b2['GRO-NOOR'][0]:.2f}-{b2['GRO-NOOR'][1]:.2f}), UTR-MIDD {g2['UTR-MIDD']:.2f} ({b2['UTR-MIDD'][0]:.2f}-{b2['UTR-MIDD'][1]:.2f}), RTM-RIJN {g2['RTM-RIJN']:.2f}, EHV-BRAB {g2['EHV-BRAB']:.2f}, MST-LIMB {g2['MST-LIMB']:.2f}, ARN-GELD {g2['ARN-GELD']:.2f}, ZWO-OVER {g2['ZWO-OVER']:.2f}.",
        f"Shortcut failure: Separate Basel models drop GRO-NOOR to EUR {rt['reflex']['ch2']['GRO-NOOR']:.2f}M and inflate UTR-MIDD to EUR {rt['reflex']['ch2']['UTR-MIDD']:.2f}M, flipping three regional books.",
    ])

    # Slide 4: Channel 3
    s4 = prs.slides.add_slide(blank)
    d3_mst, d3_rtm = fig["step3_book_details"]["MST-LIMB"], fig["step3_book_details"]["RTM-RIJN"]
    _header(s4, f"Channel 3: Stopped-Saver Recency Lifts MST-LIMB to EUR {g3['MST-LIMB']:.2f}M and Cuts RTM-RIJN to EUR {g3['RTM-RIJN']:.2f}M", 4)
    _bullets(s4, 0.55, 1.30, 12.2, 5.4, [
        f"Off-balance-sheet returner physics: Reconstructing customer-level exit-to-reentry spells across {fig['r1_controls']['retail_events_unique']:,} deduplicated lifecycle events reveals steep recency decay: recently exited depositors (tau = 1-3 months) return {fig['step3_diag']['recency_rate_ratio_1_3_vs_12_24'][0]:.1f}x to {fig['step3_diag']['recency_rate_ratio_1_3_vs_12_24'][1]:.1f}x faster than stale exits (12-24 months).",
        f"Q4 2026 maturity-wave divergence: RTM-RIJN enters January 2027 with {d3_rtm['fresh_pool_1_3m_cnt']:,} fresh stopped savers (1-3m) generating EUR {d3_rtm['ret_inflow_gold_eur_m']:.2f}M returning-client inflows against EUR {d3_rtm['gross_outflow_eur_m']:.2f}M gross redemptions, whereas MST-LIMB holds only {d3_mst['fresh_pool_1_3m_cnt']:,} fresh exits (EUR {d3_mst['ret_inflow_gold_eur_m']:.2f}M inflows vs EUR {d3_mst['gross_outflow_eur_m']:.2f}M gross).",
        f"Out-of-time 2026 Q4 placement check (F3): Recency-hazard GLM achieves MAE EUR {fal['F3']['golden']:.4f}M vs EUR {fal['F3']['reflex']:.4f}M on active-balance regressions (10.0x better) and EUR {fal['F3']['ofs_S3']:.4f}M on a flat ever-stopped rate.",
        f"Channel 3 outflows (EUR M): MST-LIMB {g3['MST-LIMB']:.2f} ({b3['MST-LIMB'][0]:.2f}-{b3['MST-LIMB'][1]:.2f}), GRO-NOOR {g3['GRO-NOOR']:.2f}, EHV-BRAB {g3['EHV-BRAB']:.2f}, ARN-GELD {g3['ARN-GELD']:.2f}, RTM-RIJN {g3['RTM-RIJN']:.2f} ({b3['RTM-RIJN'][0]:.2f}-{b3['RTM-RIJN'][1]:.2f}), UTR-MIDD {g3['UTR-MIDD']:.2f}, ZWO-OVER {g3['ZWO-OVER']:.2f}.",
        f"Shortcut failure: Active-balance regressions cut MST-LIMB to EUR {rt['reflex']['ch3']['MST-LIMB']:.2f}M and inflate RTM-RIJN to EUR {rt['reflex']['ch3']['RTM-RIJN']:.2f}M, misallocating MST-LIMB, RTM-RIJN, and UTR-MIDD.",
    ])

    # Slide 5: Variant Robustness & Falsification
    s5 = prs.slides.add_slide(blank)
    _header(s5, f"All {fig['extended_cartesian_count']:,} Multi-Family Variants Hold the Exact 8-Tranche Allocation With Zero Flips", 5)
    s5.shapes.add_picture(_make_rival_comparison_png(fig), Inches(0.85), Inches(1.20), width=Inches(11.6))
    _bullets(s5, 0.55, 5.75, 12.2, 1.15, [
        f"Sensitivity & accuracy: All 24 core Cartesian combinations, all {fig['extended_cartesian_count']:,} extended all-variant combinations including full conditional Channel 2 state-space projections, all {fig['single_step_variant_count']} single-step variants, and all 6 +/-20% forcing perturbations file 8 tranches (EUR 200M) with >= EUR {fig['min_book_margin_eur_m']:.2f}M core margin ({fig['min_book_margin_to_spread_ratio']:.2f}x spread). Composite F1-F3 MAE is EUR {fal['composite']['golden']:.4f}M vs EUR {fal['composite']['reflex']:.4f}M on shortcuts.",
    ], pt=12.0)

    # Slide 6: Final Tranche Table & Controls
    s6 = prs.slides.add_slide(blank)
    _header(s6, "January 2027 Regional Standby HQLA Tranche Schedule and Archive Controls", 6)
    rows_t = [
        ["Book", "Ch1 (EUR M)", "Ch2 (EUR M)", "Ch3 (EUR M)", "Total (EUR M)", "Reserve", "Shortfall", "Tranches", "Funding"],
    ] + [
        [
            r["book_id"], f"{r['ch1_sight_eur_m']:.2f}", f"{r['ch2_corp_rcf_eur_m']:.2f}",
            f"{r['ch3_retail_term_eur_m']:.2f}", f"{r['total_outflow_eur_m']:.2f}",
            f"{r['baseline_reserve_eur_m']:.0f}", f"{r['shortfall_eur_m']:.2f}",
            str(r["standby_tranches"]), f"EUR {r['standby_funding_eur_m']:.0f}M",
        ]
        for r in fig["book_table"]
    ] + [[
        "TOTAL",
        f"{sum(r['ch1_sight_eur_m'] for r in fig['book_table']):.2f}",
        f"{sum(r['ch2_corp_rcf_eur_m'] for r in fig['book_table']):.2f}",
        f"{sum(r['ch3_retail_term_eur_m'] for r in fig['book_table']):.2f}",
        f"{sum(r['total_outflow_eur_m'] for r in fig['book_table']):.2f}",
        f"{sum(r['baseline_reserve_eur_m'] for r in fig['book_table']):.0f}",
        f"{sum(r['shortfall_eur_m'] for r in fig['book_table']):.2f}",
        str(fig["call_total_tranches"]),
        f"EUR {fig['call_total_funding_eur_m']:.0f}M",
    ]]
    tbl_s = s6.shapes.add_table(len(rows_t), 9, Inches(0.55), Inches(1.25), Inches(12.2), Inches(4.0))
    tbl = tbl_s.table
    for ri, rdata in enumerate(rows_t):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(11 if ri > 0 else 11.2)
            p.font.bold = (ri in (0, len(rows_t) - 1) or (ri > 0 and rdata[7] == "2"))
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.RIGHT
            if ri == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif ri == len(rows_t) - 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BG
                p.font.color.rgb = NAVY
            elif rdata[7] == "2":
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xFD, 0xEB, 0xD0)
                p.font.color.rgb = TEXT
            else:
                p.font.color.rgb = TEXT

    r1 = fig["r1_controls"]
    _bullets(s6, 0.55, 5.45, 12.2, 1.35, [
        f"Reconciliation controls: {r1['sight_unique_rows']:,} sight pod-days, {r1['wholesale_unique_rows']:,} wholesale sweep-days, {r1['corp_op_unique_book_weeks']:,} stacked legacy+SAP corporate book-weeks paired with {r1['rcf_unique_rows']:,} RCF weekly records, {r1['retail_events_unique']:,} deduplicated retail lifecycle events, and {r1['retail_active_rows']:,} active Dec-2026 retail contracts.",
        "Governance exclusions: Applied APPROVED_2027 reserves (EUR 535.0M) and 2-tranche regional collateral cap; excluded DRAFT_2026 reserves, NEW_TO_BANK_PLACEMENT inflows, mortgage prepayments, branch IFRS 16 leases, and Treasury IT budget per ALCO-LCR-2027 Sections 1.2, 1.3, and 3.3.",
    ], pt=11.5)

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["pptx"]]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PERSONAS["alm_head"][0],
        last_by=WD.PERSONAS["cro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Rijnveld January 2027 Severe-Stress Liquidity ALCO Briefing",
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
