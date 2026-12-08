#!/usr/bin/env python3
"""Build ag_task12 v2 golden deliverables (CSV + 6-tab live-formula XLSX verified via LibreOffice Calc)."""
import csv
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))
import postprocess  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
GOLDEN_ZIP = os.path.join(TASK_DIR, "golden.zip")
EET = ZoneInfo("Europe/Helsinki")


def _verify_libreoffice_formulas(xlsx_path, figs):
    with tempfile.TemporaryDirectory(prefix="lo_ag12_") as td:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", td, xlsx_path],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        out_fp = os.path.join(td, os.path.basename(xlsx_path))
        wb = openpyxl.load_workbook(out_fp, data_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for val in row:
                    if isinstance(val, str) and val.startswith(("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "Err:")):
                        raise AssertionError(f"Excel formula error in {ws.title}: {val}")
        ws_mod = wb["Pool_Recovery_Model"]
        order = figs["desc_order"]
        for idx, p in enumerate(order, start=1):
            r = 4 + idx
            net_v = float(ws_mod.cell(r, 8).value)
            exp_v = figs["pools"][p]["net_recovery_pct"]
            assert abs(net_v - exp_v) < 1e-4, f"LibreOffice formula mismatch on {p}: {net_v} vs {exp_v}"
        port_v = float(ws_mod.cell(12, 8).value)
        assert abs(port_v - figs["golden"]["A_portfolio_mean_recovery_pct"]) < 1e-4, "Portfolio mean mismatch"
        sh_v = float(ws_mod.cell(12, 11).value)
        assert abs(sh_v - figs["golden"]["A_total_shortfall_pp"]) < 1e-4, "Shortfall sum mismatch"


def build_golden():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    figs = json.load(open(FIGURES_PATH, encoding="utf-8"))
    order = figs["desc_order"]
    pdet = figs["pools"]
    fl = figs["falsification"]
    wm = figs["writeup_metrics"]
    fp = figs["fitted_params"]

    # 1. CSV Recovery Review
    csv_path = os.path.join(GOLDEN_DIR, "savokarjala_recovery_review_2027.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "pool_code", "pool_name", "recovery_rank",
            "gross_collateral_realization_pct", "judicial_pv_24m_factor_pct",
            "garnishment_pv_24m_pct", "projected_net_recovery_pct",
            "range_low_pct", "range_high_pct", "shortfall_below_52_pp", "workout_channel",
        ])
        for idx, p in enumerate(order, start=1):
            pd = pdet[p]
            w.writerow([
                p, pd["pool_name"], idx,
                f"{pd['coll_realization_pct']:.2f}", f"{pd['court_pv_24m_pct']:.2f}",
                f"{pd['garn_pv_24m_pct']:.2f}", f"{pd['net_recovery_pct']:.2f}",
                f"{pd['band_low_pct']:.2f}", f"{pd['band_high_pct']:.2f}",
                f"{pd['shortfall_below_52_pp']:.2f}", pd["workout_channel"],
            ])

    # 2. 6-tab live-formula Excel Workbook
    wb = openpyxl.Workbook()
    NAVY = "1B365D"
    SLATE = "334E68"
    GREEN_BG = "E6F4EA"
    AMBER_BG = "FEF7E0"
    RED_BG = "FCE8E6"
    ZEBRA = "F8FAFC"

    title_f = Font(name="Calibri", size=13, bold=True, color=NAVY)
    sub_f = Font(name="Calibri", size=10, italic=True, color="475569")
    hdr_f = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bf = Font(name="Calibri", size=10)
    bold_f = Font(name="Calibri", size=10, bold=True)
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_hdr(ws, row_idx, ncols, fill_hex=NAVY):
        fill = PatternFill("solid", fgColor=fill_hex)
        for ci in range(1, ncols + 1):
            c = ws.cell(row_idx, ci)
            c.fill = fill
            c.font = hdr_f
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr

    def _autofit(ws):
        for ci, col in enumerate(ws.columns, start=1):
            w = max((len(str(x.value or "")) for x in col if not isinstance(x, openpyxl.cell.cell.MergedCell)), default=10) + 3
            ws.column_dimensions[get_column_letter(ci)].width = min(max(w, 12), 40)

    # Tab 1: Executive_Summary
    ws1 = wb.active
    ws1.title = "Executive_Summary"
    ws1["A1"] = "Savo-Karjala Osuusluotto - 2027 Distressed-Credit Recovery Valuation & Workout Allocation"
    ws1["A1"].font = title_f
    ws1.merge_cells("A1:G1")
    ws1["A2"] = "Standard SKO-2027-03 | Internal Legal >= 52.0% | Hybrid Agency 32.0% to < 52.0% | External Sale < 32.0% | r = 0.5%/mo, H = 24m"
    ws1["A2"].font = sub_f
    ws1.merge_cells("A2:G2")
    ws1.append([])
    ws1.append(["Metric / Critical Component", "Golden Value", "216-Combo Low", "216-Combo High", "Unit", "Scope / Reference"])
    _style_hdr(ws1, 4, 6)
    exec_rows = [
        ("Full-Portfolio Mean 24m Net Recovery", "='Pool_Recovery_Model'!H12", figs["bands"]["A_portfolio_mean_recovery_pct"][0], figs["bands"]["A_portfolio_mean_recovery_pct"][1], "% EAD", "Unweighted mean of all 7 active pools"),
        ("Total Portfolio Shortfall (< 52% Hurdle)", "='Pool_Recovery_Model'!K12", figs["bands"]["A_total_shortfall_pp"][0], figs["bands"]["A_total_shortfall_pp"][1], "pp", "Sum of max(0, 52 - Net Recovery)"),
        ("C1: KUOP-SAVO Gross Collateral Realization Rate", "='Pool_Recovery_Model'!D11", figs["bands"]["C1_kuop_coll_realization_pct"][0], figs["bands"]["C1_kuop_coll_realization_pct"][1], "% EAD", "Nonlinear parcel-deed waterfall deconvolution"),
        ("C2: JOEN-KARJ 24m Discounted Garnishment Recovery", "='Pool_Recovery_Model'!G10", figs["bands"]["C2_joen_garn_pv_pct"][0], figs["bands"]["C2_joen_garn_pv_pct"][1], "% EAD", "Nonlinear employer-batch ETUOIK deconvolution"),
        ("C3: TAMP-PIRK 24m Judicial PV Realization Factor", "='Pool_Recovery_Model'!E9", figs["bands"]["C3_tamp_court_pv_pct"][0], figs["bands"]["C3_tamp_court_pv_pct"][1], "%", "Two-stage court queue stock-flow conservation"),
    ]
    for off, (lbl, formula, lo, hi, unit, desc) in enumerate(exec_rows):
        r = 5 + off
        ws1.cell(r, 1, lbl).font = bold_f
        c_v = ws1.cell(r, 2, formula)
        c_v.number_format = "0.00"
        c_v.font = bold_f
        ws1.cell(r, 3, lo).number_format = "0.00"
        ws1.cell(r, 4, hi).number_format = "0.00"
        ws1.cell(r, 5, unit).alignment = Alignment(horizontal="center")
        ws1.cell(r, 6, desc)
        for ci in range(1, 7):
            ws1.cell(r, ci).border = bdr
            if ci >= 3:
                ws1.cell(r, ci).font = bf

    ws1.cell(12, 1, "Deconvolved Structural Parameters (Blind Multi-Table Estimates)").font = bold_f
    ws1.cell(13, 1, "Asset Class / Sector")
    ws1.cell(13, 2, "Parameter")
    ws1.cell(13, 3, "Estimated Rate")
    _style_hdr(ws1, 13, 3, fill_hex=SLATE)
    pr = 14
    for cname, aval in fp["alpha_by_class"].items():
        ws1.cell(pr, 1, cname).font = bf
        ws1.cell(pr, 2, "Gross Auction Realization (alpha)").font = bf
        ws1.cell(pr, 3, aval).number_format = "0.0000"
        for ci in range(1, 4):
            ws1.cell(pr, ci).border = bdr
        pr += 1
    ws1.cell(pr, 1, "UNSECURED_DEFICIENCY").font = bf
    ws1.cell(pr, 2, "Deficiency Recovery (u)").font = bf
    ws1.cell(pr, 3, fp["unsec_rate"]).number_format = "0.0000"
    for ci in range(1, 4):
        ws1.cell(pr, ci).border = bdr
    pr += 1
    for sname, gval in fp["gamma_by_sector"].items():
        ws1.cell(pr, 1, sname).font = bf
        ws1.cell(pr, 2, "Monthly Garnishable Wage Share (gamma)").font = bf
        ws1.cell(pr, 3, gval).number_format = "0.0000"
        for ci in range(1, 4):
            ws1.cell(pr, ci).border = bdr
        pr += 1

    # Tab 2: Pool_Recovery_Model (live linked formulas)
    ws2 = wb.create_sheet("Pool_Recovery_Model")
    ws2["A1"] = "2027 Distressed-Credit Pool Net Recovery Model (SKO-2027-03)"
    ws2["A1"].font = title_f
    ws2.merge_cells("A1:L1")
    ws2["A2"] = "Net Recovery (%) = Collateral Realization (%) * (Judicial PV Factor (%) / 100) + 24m Discounted Garnishment (%)"
    ws2["A2"].font = sub_f
    ws2.merge_cells("A2:L2")
    ws2.append([])
    hdr2 = [
        "Rank", "Pool Code", "Regional Credit Pool", "Collateral Realization (%)",
        "Judicial PV 24m (%)", "Discounted Collateral (%)", "Garnishment PV 24m (%)",
        "Net Recovery (%)", "216-Combo Low (%)", "216-Combo High (%)",
        "Shortfall < 52% (pp)", "Workout Channel",
    ]
    ws2.append(hdr2)
    _style_hdr(ws2, 4, len(hdr2))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws2.cell(r, 1, idx).alignment = Alignment(horizontal="center")
        ws2.cell(r, 2, p).font = bold_f
        ws2.cell(r, 3, pd["pool_name"])
        ws2.cell(r, 4, f"='Collateral_Settlement_Schedule'!G{r}").number_format = "0.00"
        ws2.cell(r, 5, f"='Court_Enforcement_Schedule'!I{r}").number_format = "0.00"
        ws2.cell(r, 6, f"=D{r}*(E{r}/100)").number_format = "0.00"
        ws2.cell(r, 7, f"='Payroll_Garnishment_Schedule'!F{r}").number_format = "0.00"
        ws2.cell(r, 8, f"=F{r}+G{r}").number_format = "0.00"
        ws2.cell(r, 9, pd["band_low_pct"]).number_format = "0.00"
        ws2.cell(r, 10, pd["band_high_pct"]).number_format = "0.00"
        ws2.cell(r, 11, f"=MAX(0,52-H{r})").number_format = "0.00"
        ws2.cell(r, 12, f'=IF(H{r}>=52,"Internal Legal",IF(H{r}>=32,"Hybrid Agency","External Sale"))').alignment = Alignment(horizontal="center")
        fill_c = GREEN_BG if pd["workout_channel"] == "Internal Legal" else (AMBER_BG if pd["workout_channel"] == "Hybrid Agency" else RED_BG)
        for ci in range(1, 13):
            c = ws2.cell(r, ci)
            c.border = bdr
            if ci != 2:
                c.font = bold_f if ci in (8, 12) else bf
            if ci == 12:
                c.fill = PatternFill("solid", fgColor=fill_c)
            elif idx % 2 == 0:
                c.fill = PatternFill("solid", fgColor=ZEBRA)

    ws2.cell(12, 2, "PORTFOLIO").font = bold_f
    ws2.cell(12, 3, "Unweighted Mean / Total Shortfall (<52%)").font = bold_f
    ws2.cell(12, 4, "=AVERAGE(D5:D11)").number_format = "0.00"
    ws2.cell(12, 5, "=AVERAGE(E5:E11)").number_format = "0.00"
    ws2.cell(12, 6, "=AVERAGE(F5:F11)").number_format = "0.00"
    ws2.cell(12, 7, "=AVERAGE(G5:G11)").number_format = "0.00"
    ws2.cell(12, 8, "=AVERAGE(H5:H11)").number_format = "0.00"
    ws2.cell(12, 11, "=SUM(K5:K11)").number_format = "0.00"
    for ci in range(1, 13):
        ws2.cell(12, ci).border = bdr
        ws2.cell(12, ci).font = bold_f

    # Tab 3: Collateral_Settlement_Schedule (S1)
    ws3 = wb.create_sheet("Collateral_Settlement_Schedule")
    ws3["A1"] = "S1: Active Book Parcel Encumbrance & Nonlinear Bundle-Deconvolved Collateral Realization"
    ws3["A1"].font = title_f
    ws3.merge_cells("A1:G1")
    ws3["A2"] = "Estimated from 4,200 multi-loan closed bundles & 40,000+ Land Registry bearer deeds (zero loan-level sale prices)"
    ws3["A2"].font = sub_f
    ws3.merge_cells("A2:G2")
    ws3.append([])
    hdr3 = [
        "Pool Code", "Active Accounts", "Active EAD (EUR M)", "Mean LTV (Appraised/EAD)",
        "Prior-Encumbered EAD (%)", "Prior Deeds / Appraised (%)",
        "Golden Collateral Realization (%)",
    ]
    ws3.append(hdr3)
    _style_hdr(ws3, 4, len(hdr3))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws3.cell(r, 1, p).font = bold_f
        ws3.cell(r, 2, pd["active_accounts"]).number_format = "#,##0"
        ws3.cell(r, 3, pd["active_ead_eur_m"]).number_format = "0.000"
        ws3.cell(r, 4, pd["mean_ltv"]).number_format = "0.00"
        ws3.cell(r, 5, pd["prior_encumbered_ead_pct"]).number_format = "0.00"
        ws3.cell(r, 6, pd["mean_prior_to_appraised_pct"]).number_format = "0.00"
        ws3.cell(r, 7, pd["coll_realization_pct"]).number_format = "0.00"
        for ci in range(1, 8):
            ws3.cell(r, ci).border = bdr
            if ci != 1:
                ws3.cell(r, ci).font = bold_f if ci == 7 else bf

    # Tab 4: Payroll_Garnishment_Schedule (S2)
    ws4 = wb.create_sheet("Payroll_Garnishment_Schedule")
    ws4["A1"] = "S2: Active Oct-2026 Creditor Docket & Super-Priority ETUOIK Payroll-Garnishment Recovery"
    ws4["A1"].font = title_f
    ws4.merge_cells("A1:G1")
    ws4["A2"] = f"Deconvolved from 19,040 pooled employer monthly batches | 24m continuous annuity factor = {wm['annuity_24m']:.4f} mo (r = 0.5%/mo)"
    ws4["A2"].font = sub_f
    ws4.merge_cells("A2:G2")
    ws4.append([])
    hdr4 = [
        "Pool Code", "Active Accounts", "Accounts with ETUOIK (%)",
        "Mean Savo Ordinary Share (%)", "Mean Monthly Bank Receipt (EUR)",
        "24m Discounted Garnishment (% EAD)", "Regional Pool",
    ]
    ws4.append(hdr4)
    _style_hdr(ws4, 4, len(hdr4))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws4.cell(r, 1, p).font = bold_f
        ws4.cell(r, 2, pd["active_accounts"]).number_format = "#,##0"
        ws4.cell(r, 3, pd["etuoik_active_pct"]).number_format = "0.00"
        ws4.cell(r, 4, pd["mean_savo_ord_share_pct"]).number_format = "0.00"
        ws4.cell(r, 5, pd["mean_monthly_remit_eur"]).number_format = "#,##0.00"
        ws4.cell(r, 6, pd["garn_pv_24m_pct"]).number_format = "0.00"
        ws4.cell(r, 7, pd["pool_name"])
        for ci in range(1, 8):
            ws4.cell(r, ci).border = bdr
            if ci != 1:
                ws4.cell(r, ci).font = bold_f if ci == 6 else bf

    # Tab 5: Court_Enforcement_Schedule (S3)
    ws5 = wb.create_sheet("Court_Enforcement_Schedule")
    ws5["A1"] = "S3: Two-Stage District-Court Queue Stock-Flow Conservation & 24m Judicial PV Factor"
    ws5["A1"].font = title_f
    ws5.merge_cells("A1:K1")
    ws5["A2"] = "Exact monthly mass balance Q_A(t) + Q_B(t) = Q_total(t) from 2021 census & AUCTION_ORDER statutory fees (r = 0.5%/mo, H = 24m)"
    ws5["A2"].font = sub_f
    ws5.merge_cells("A2:K2")
    ws5.append([])
    hdr5 = [
        "Pool Code", "Court Code", "Stage A Backlog (Oct 2026)", "Stage B Backlog (Oct 2026)",
        "Total Pending (Oct 2026)", "2026 Mean A->B Fees/mo", "2026 Mean Settlements/mo",
        "Fitted mu_A / mu_B (/mo)", "24m Judicial PV Factor (%)", "2021 Census Q_A / Q_B", "District Court",
    ]
    ws5.append(hdr5)
    _style_hdr(ws5, 4, len(hdr5))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws5.cell(r, 1, p).font = bold_f
        ws5.cell(r, 2, pd["court_code"]).alignment = Alignment(horizontal="center")
        ws5.cell(r, 3, pd["qa_oct2026"]).number_format = "#,##0"
        ws5.cell(r, 4, pd["qb_oct2026"]).number_format = "#,##0"
        ws5.cell(r, 5, f"=C{r}+D{r}").number_format = "#,##0"
        ws5.cell(r, 6, pd["mean_a2b_2026"]).number_format = "0.0"
        ws5.cell(r, 7, pd["mean_bout_2026"]).number_format = "0.0"
        ws5.cell(r, 8, f"{pd['mu_a']:.4f} / {pd['mu_b']:.4f}").alignment = Alignment(horizontal="center")
        ws5.cell(r, 9, pd["court_pv_24m_pct"]).number_format = "0.00"
        ws5.cell(r, 10, f"{pd['qa_init']} / {pd['qb_init']}").alignment = Alignment(horizontal="center")
        ws5.cell(r, 11, pd["court_name"])
        for ci in range(1, 12):
            ws5.cell(r, ci).border = bdr
            if ci != 1:
                ws5.cell(r, ci).font = bold_f if ci == 9 else bf

    # Tab 6: Sensitivity_Falsification
    ws6 = wb.create_sheet("Sensitivity_Falsification")
    ws6["A1"] = "Cross-Specification Bands (216 Cartesian Combos) & Indirect Falsification Diagnostics (F1-F3)"
    ws6["A1"].font = title_f
    ws6.merge_cells("A1:I1")
    ws6["A2"] = "0/216 Cartesian Tier Flips | 0/216 Rank Swaps | 0/6 Perturbation Flips | Zero Observed Loan/Worker Targets"
    ws6["A2"].font = sub_f
    ws6.merge_cells("A2:I2")
    ws6.append([])
    hdr6a = [
        "Pool Code", "Golden Net Recovery (%)", "216-Combo Low (%)", "216-Combo High (%)",
        "Band Width (pp)", "Strongest Linear Route (%)", "Pooled Reflex Route (%)", "Golden Channel", "Linear Route Channel (Wrong)",
    ]
    ws6.append(hdr6a)
    _style_hdr(ws6, 4, len(hdr6a))
    for idx, p in enumerate(order, start=1):
        r = 4 + idx
        pd = pdet[p]
        ws6.cell(r, 1, p).font = bold_f
        ws6.cell(r, 2, f"='Pool_Recovery_Model'!H{r}").number_format = "0.00"
        ws6.cell(r, 3, pd["band_low_pct"]).number_format = "0.00"
        ws6.cell(r, 4, pd["band_high_pct"]).number_format = "0.00"
        ws6.cell(r, 5, f"=D{r}-C{r}").number_format = "0.00"
        ws6.cell(r, 6, pd["rigorous_recovery_pct"]).number_format = "0.00"
        ws6.cell(r, 7, pd["reflex_recovery_pct"]).number_format = "0.00"
        ws6.cell(r, 8, pd["workout_channel"]).alignment = Alignment(horizontal="center")
        ws6.cell(r, 9, figs["routes"]["rigorous"]["tiers"][p]).alignment = Alignment(horizontal="center")
        for ci in range(1, 10):
            ws6.cell(r, ci).border = bdr
            if ci != 1:
                ws6.cell(r, ci).font = bold_f if ci == 2 else bf

    ws6.cell(14, 1, "Indirect Stratified Falsification (F1 High-Encumbrance Bundles, F2 Heavy-ETUOIK Batches, F3 TAMP-PIRK Stage A->B Flow)").font = bold_f
    hdr6b = ["Route / Specification", "F1 Bundle Bias (pp)", "F2 Employer Batch Bias (%)", "F3 Stage A->B Error (%)", "Total Falsification Error"]
    for ci, h in enumerate(hdr6b, start=1):
        ws6.cell(15, ci, h)
    _style_hdr(ws6, 15, len(hdr6b), fill_hex=SLATE)
    fal_rows = [
        ("Golden (Nonlinear Waterfall + ETUOIK First-Cut + Two-Stage Stock-Flow)", fl["F1_gold_bias_pp"], fl["F2_gold_bias_pct"], fl["F3_gold_err_pct"], fl["sum_golden"]),
        ("Strongest Linear Route (Linear Net-Equity + No-ETUOIK OLS + 1-Stage EWMA)", fl["F1_rig_bias_pp"], fl["F2_rig_bias_pct"], fl["F3_rig_err_pct"], fl["sum_rigorous"]),
        ("One-Fact Shortcuts (No-Prior Deconv / Pro-Rata ETUOIK / 12m 1-Stage)", fl["F1_ofs_bias_pp"], fl["F2_ofs_bias_pct"], fl["F3_ofs_err_pct"], fl["sum_ofs"]),
        ("Pooled Reflex Route (Pool Bundle Avg / Pool Garn Rate / 5y 1-Stage)", fl["F1_ref_bias_pp"], fl["F2_ref_bias_pct"], fl["F3_ref_err_pct"], fl["sum_reflex"]),
    ]
    for off, (rn, e1, e2, e3, tot) in enumerate(fal_rows):
        r = 16 + off
        ws6.cell(r, 1, rn).font = bold_f if off == 0 else bf
        ws6.cell(r, 2, e1).number_format = "0.00"
        ws6.cell(r, 3, e2).number_format = "0.00"
        ws6.cell(r, 4, e3).number_format = "0.00"
        ws6.cell(r, 5, tot).number_format = "0.00"
        for ci in range(1, 6):
            ws6.cell(r, ci).border = bdr
            if off == 0:
                ws6.cell(r, ci).fill = PatternFill("solid", fgColor=GREEN_BG)

    for ws in wb.worksheets:
        _autofit(ws)
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    xlsx_path = os.path.join(GOLDEN_DIR, "savokarjala_recovery_model_2027.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, "Mikko Korhonen", "Sanna Virtanen",
        "2026-10-31T10:30:00Z", "2026-10-31T15:15:00Z",
        title="Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Model",
        excel=True, company="Savo-Karjala Osuusluotto",
    )
    _verify_libreoffice_formulas(xlsx_path, figs)

    postprocess.own_mtimes(GOLDEN_DIR, {
        "savokarjala_recovery_review_2027.csv": dt.datetime(2026, 10, 31, 15, 10, 12, tzinfo=EET),
        "savokarjala_recovery_model_2027.xlsx": dt.datetime(2026, 10, 31, 15, 18, 28, tzinfo=EET),
    })
    postprocess.zip_folder(GOLDEN_DIR, GOLDEN_ZIP, zone="Europe/Helsinki")
    print(f"Built {GOLDEN_ZIP} (CSV + 6-tab live-formula XLSX verified via LibreOffice Calc).")


if __name__ == "__main__":
    build_golden()
