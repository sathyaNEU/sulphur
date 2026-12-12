#!/usr/bin/env python3
"""task34/generator/deliver.py: Build all three requested golden deliverables under task34/golden/
strictly from generator/figures.json, polished per golden-realism and normalized via postprocess.py
(normalize_ooxml, normalize_pptx, own_mtimes; PNG charts with Software=None):
  1. regional_pd_and_spread_2027.csv
  2. svealand_sme_allocation_2027.xlsx  (7 domain-native tabs: Executive_Call, Regional_Net_Spreads,
     WC_Cycle_Book, Term_Loan_Book, CRE_SPV_Book, Model_Checks, Method_Comparisons)
  3. svealand_credit_committee_2027.pptx (6-slide executive Board deck with charts)
"""
import csv
import io
import json
import os
import re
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
REGIONS = WD.REGIONS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_csv(golden_dir, fig):
    out_path = os.path.join(golden_dir, GF["csv"])
    fields = [
        "rank", "region_code", "region_name", "margin_2027_bps",
        "wc_pd_2027_pct", "tl_pd_2027_pct", "cre_pd_2027_pct",
        "total_el_2027_bps", "net_credit_spread_2027_bps",
        "clears_200bps_hurdle", "funding_decision", "allocated_sleeve_sekm",
    ]
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for rec in fig["region_table"]:
            w.writerow([
                rec["rank"],
                rec["region_code"],
                rec["region_name"],
                f"{rec['margin_2027_bps']:.1f}",
                f"{rec['wc_pd_2027_pct']:.3f}",
                f"{rec['tl_pd_2027_pct']:.3f}",
                f"{rec['cre_pd_2027_pct']:.3f}",
                f"{rec['total_el_bps']:.2f}",
                f"{rec['net_spread_2027_bps']:.2f}",
                "YES" if rec["clears_200bps_hurdle"] else "NO",
                rec["funding_decision"],
                f"{rec['allocated_sleeve_sekm']:.1f}",
            ])
    return out_path


def _inject_cached(xlsx_path, cached_by_sheet):
    """Inject exact cached formula results into worksheet XMLs prior to postprocess normalization."""
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for nm, data in items:
        if nm in cached_by_sheet:
            s = data.decode("utf-8")
            for cref, (val, is_str) in cached_by_sheet[nm].items():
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
    with zipfile.ZipFile(xlsx_path, "w") as zout:
        for nm, data in new_items:
            zout.writestr(nm, data)


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    tint_fund = PatternFill("solid", fgColor="E6F4EA")
    tint_run = PatternFill("solid", fgColor="EBF3FA")
    tint_call = PatternFill("solid", fgColor="EBF3FA")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    tot_fill = PatternFill("solid", fgColor="DCE6F1")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_sub = Font(name="Calibri", size=11, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111827")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    thin = Side(style="thin", color="CBD5E1")
    med_top = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=med_top, bottom=med_top)

    def _style_table(ws, start_row, headers, rows, widths, num_fmts=None, hi_rows=None, run_rows=None, total_last=False, freeze=True):
        num_fmts = num_fmts or {}
        hi_rows = hi_rows or set()
        run_rows = run_rows or set()
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(start_row, ci, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[start_row].height = 28
        for idx, row in enumerate(rows):
            ri = start_row + 1 + idx
            is_tot = total_last and (idx == len(rows) - 1)
            is_hi = idx in hi_rows
            is_run = idx in run_rows
            fill = tot_fill if is_tot else (tint_fund if is_hi else (tint_run if is_run else (zebra if idx % 2 == 1 else None)))
            for ci, val in enumerate(row, start=1):
                c = ws.cell(ri, ci, val)
                c.font = f_bold if (is_tot or (is_hi and ci in (1, 2, len(headers) - 1, len(headers)))) else f_body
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
        if freeze:
            ws.freeze_panes = f"A{start_row + 1}"

    rtab = fig["region_table"]
    rt = fig["routes"]
    fal = fig["falsification"]
    am = fig["archive_meta"]
    d1 = fig["step1_diag"]
    d2 = fig["step2_diag"]
    d3 = fig["step3_diag"]

    funded_str = ", ".join(f"{r['region_name']} ({r['region_code']})" for r in rtab[:3])
    runner_rec = rtab[3]
    declined_str = ", ".join(f"{r['region_name']} ({r['region_code']})" for r in rtab[4:])

    # -------------------------------------------------------------------------
    # Sheet 1: Executive_Call (opens directly on the Board decision + controls)
    # -------------------------------------------------------------------------
    ws0 = wb.active
    ws0.title = "Executive_Call"
    ws0["A1"] = f"Svealand Kredit- och Handelsbank AB | 2027 SME Credit Allocation Call ({WD.BRIEF_CODE})"
    ws0["A1"].font = f_title
    ws0["A2"] = (
        f"Board Call: Fund {funded_str} with three equal SEK 300.0 million sleeves (SEK 900.0 million total) "
        f"clearing the 200.0 bps net spread screen under {WD.BRIEF_CODE}, naming {runner_rec['region_name']} "
        f"({runner_rec['region_code']}) as closest runner-up and declining {declined_str}."
    )
    ws0["A2"].font = f_call
    ws0["A2"].fill = tint_call
    ws0.merge_cells("A2:G2")
    ws0.row_dimensions[2].height = 32
    ws0["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    exec_headers = [
        "Desk Code", "Regional Desk", "2027 Net Spread (bps)", "Rank",
        "200 bps Screen", "Funding Decision", "Allocated Sleeve (SEK M)",
    ]
    exec_rows = []
    cached_s1 = {}
    for idx, rec in enumerate(rtab):
        re_i = 5 + idx
        exec_rows.append([
            f"=Regional_Net_Spreads!A{re_i}",
            f"=Regional_Net_Spreads!B{re_i}",
            f"=Regional_Net_Spreads!H{re_i}",
            f"=Regional_Net_Spreads!I{re_i}",
            f"=Regional_Net_Spreads!J{re_i}",
            f"=Regional_Net_Spreads!K{re_i}",
            f"=Regional_Net_Spreads!L{re_i}",
        ])
        el_v = 100.0 * (0.35 * 0.65 * rec["wc_pd_2027_pct"] + 0.35 * 0.60 * rec["tl_pd_2027_pct"] + 0.30 * 0.56 * rec["cre_pd_2027_pct"])
        ns_v = rec["margin_2027_bps"] - el_v
        cached_s1[f"A{re_i}"] = (rec["region_code"], True)
        cached_s1[f"B{re_i}"] = (rec["region_name"], True)
        cached_s1[f"C{re_i}"] = (f"{ns_v:.2f}", False)
        cached_s1[f"D{re_i}"] = (str(rec["rank"]), False)
        cached_s1[f"E{re_i}"] = ("PASS" if rec["clears_200bps_hurdle"] else "FAIL", True)
        cached_s1[f"F{re_i}"] = (rec["funding_decision"], True)
        cached_s1[f"G{re_i}"] = (f"{rec['allocated_sleeve_sekm']:.1f}", False)

    exec_rows.append([
        "TOTAL", "Three Equal SEK 300.0M Sleeves Placed",
        "=AVERAGE(C5:C11)", "", "4 Clear Screen", "3 Funded / 1 Runner-Up", "=SUM(G5:G11)",
    ])
    cached_s1["C12"] = (f"{sum(r['net_spread_2027_bps'] for r in rtab)/7.0:.2f}", False)
    cached_s1["G12"] = (f"{sum(r['allocated_sleeve_sekm'] for r in rtab):.1f}", False)

    _style_table(
        ws0, 4, exec_headers, exec_rows,
        [13, 36, 22, 9, 16, 22, 22],
        num_fmts={3: "0.00", 4: "0", 7: "#,##0.0"},
        hi_rows={0, 1, 2}, run_rows={3}, total_last=True,
    )

    ws0["A14"] = "Filing Basis, Archive Perimeter, and Stability Controls"
    ws0["A14"].font = f_sub
    ctrl_rows = [
        ["Books close and archive freeze", f"Portfolio books closed {WD.BOOKS_CLOSE}; core-banking extracts frozen {WD.AS_OF} under {WD.BRIEF_CODE}."],
        ["Budget and screen rule", f"SEK {fig['budget_sekm']:.1f}M total placed in three equal SEK {fig['sleeve_sekm']:.1f}M sleeves to Top 3 desks >= {fig['hurdle_bps']:.1f} bps; fourth-ranked desk named closest runner-up."],
        ["Spread formula and parameters", "NetSpread_b = Margin_b - 100*(0.35*0.65*PD_WC + 0.35*0.60*PD_TL + 0.30*0.56*PD_CRE) from book_parameters_2027.xlsx at M_2027 = 0.00."],
        ["Conformed archive counts", f"WC: {am['wc_closed_unique']:,} closed + {am['wc_active_unique']:,} active + {am['wc_flows_unique']:,} clearing txns; TL: {am['tl_hist_unique']:,} closed + {am['tl_2026_unique']:,} active; CRE: {am['cre_hist_unique']:,} closed + {am['cre_book26_rows']:,} active ({am['cre_parents_rows']:,} parent snapshots, {am['cre_maturity_rows']:,} maturity rows)."],
        ["Out-of-scope exclusions", "Excluded corporate branch staffing/premises records, retail residential mortgage benchmarks, and IT archive-freeze correspondence per SKH-2027-CAF Section 1.3."],
        ["Decision clearance and robustness", f"Third-ranked {rtab[2]['region_code']} ({rtab[2]['net_spread_2027_bps']:.2f} bps) clears runner-up {rtab[3]['region_code']} ({rtab[3]['net_spread_2027_bps']:.2f} bps) by {fig['golden_top3_gap_bps']:.2f} bps; {fig['cartesian_flips']}/{fig['cartesian_variant_count']:,} specification flips (min gap {fig['cartesian_min_top3_gap_bps']:.2f} bps); 6/6 +/-10% stress checks hold."],
        ["Rounding convention", "All spread arithmetic computed at full precision from unrounded channel PDs; display shows PDs to 3 decimals, spreads to 2 decimals, margins to 1 decimal."],
    ]
    _style_table(ws0, 15, ["Control Item", "Applied Basis"], ctrl_rows, [30, 108], freeze=False)
    for r_i in range(16, 16 + len(ctrl_rows)):
        ws0.merge_cells(start_row=r_i, start_column=2, end_row=r_i, end_column=7)
        ws0.cell(r_i, 2).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws0.row_dimensions[r_i].height = 24
    ws0.merge_cells("B15:G15")

    # -------------------------------------------------------------------------
    # Sheet 2: Regional_Net_Spreads (live Excel formula engine)
    # -------------------------------------------------------------------------
    ws1 = wb.create_sheet("Regional_Net_Spreads")
    ws1["A1"] = f"2027 Risk-Adjusted Net Credit Spread Schedule by Regional Desk ({WD.BRIEF_CODE})"
    ws1["A1"].font = f_title
    ws1["A2"] = (
        "Live formulas pull each desk's 2027 sub-book default rates from WC_Cycle_Book, Term_Loan_Book, and CRE_SPV_Book "
        "and apply SKH-2027-CAF fixed weights (35% / 35% / 30%) and LGDs (65% / 60% / 56%) against DESK_MARGINS."
    )
    ws1["A2"].font = f_note

    sum_headers = [
        "Desk Code", "Regional Desk", "2027 Margin (bps)",
        "WC PD 2027 (%)", "TL PD 2027 (%)", "CRE PD 2027 (%)",
        "Total EL (bps)", "Net Credit Spread (bps)", "Rank",
        "200 bps Screen", "Funding Decision", "Allocated Sleeve (SEK M)",
    ]
    sum_rows = []
    cached_s2 = {}
    for idx, rec in enumerate(rtab):
        re_i = 5 + idx
        sum_rows.append([
            rec["region_code"],
            rec["region_name"],
            rec["margin_2027_bps"],
            f"=WC_Cycle_Book!C{re_i}",
            f"=Term_Loan_Book!C{re_i}",
            f"=CRE_SPV_Book!C{re_i}",
            f"=100*(0.35*0.65*D{re_i}+0.35*0.60*E{re_i}+0.30*0.56*F{re_i})",
            f"=C{re_i}-G{re_i}",
            f"=RANK(H{re_i},$H$5:$H$11)",
            f'=IF(H{re_i}>=200,"PASS","FAIL")',
            f'=IF(AND(H{re_i}>=200,I{re_i}<=3),"FUND",IF(I{re_i}=4,"RUNNER_UP","DECLINE"))',
            f"=IF(AND(H{re_i}>=200,I{re_i}<=3),300,0)",
        ])
        el_v = 100.0 * (0.35 * 0.65 * rec["wc_pd_2027_pct"] + 0.35 * 0.60 * rec["tl_pd_2027_pct"] + 0.30 * 0.56 * rec["cre_pd_2027_pct"])
        ns_v = rec["margin_2027_bps"] - el_v
        cached_s2[f"D{re_i}"] = (f"{rec['wc_pd_2027_pct']:.3f}", False)
        cached_s2[f"E{re_i}"] = (f"{rec['tl_pd_2027_pct']:.3f}", False)
        cached_s2[f"F{re_i}"] = (f"{rec['cre_pd_2027_pct']:.3f}", False)
        cached_s2[f"G{re_i}"] = (f"{el_v:.2f}", False)
        cached_s2[f"H{re_i}"] = (f"{ns_v:.2f}", False)
        cached_s2[f"I{re_i}"] = (str(rec["rank"]), False)
        cached_s2[f"J{re_i}"] = ("PASS" if rec["clears_200bps_hurdle"] else "FAIL", True)
        cached_s2[f"K{re_i}"] = (rec["funding_decision"], True)
        cached_s2[f"L{re_i}"] = (f"{rec['allocated_sleeve_sekm']:.1f}", False)

    sum_rows.append([
        "SUMMARY", "Equal-Weighted Mean / Total Budget",
        "=AVERAGE(C5:C11)", "=AVERAGE(D5:D11)", "=AVERAGE(E5:E11)", "=AVERAGE(F5:F11)",
        "=AVERAGE(G5:G11)", "=AVERAGE(H5:H11)", "", "", "3 Funded Sleeves", "=SUM(L5:L11)",
    ])
    cached_s2["C12"] = (f"{sum(r['margin_2027_bps'] for r in rtab)/7.0:.1f}", False)
    cached_s2["D12"] = (f"{sum(r['wc_pd_2027_pct'] for r in rtab)/7.0:.3f}", False)
    cached_s2["E12"] = (f"{sum(r['tl_pd_2027_pct'] for r in rtab)/7.0:.3f}", False)
    cached_s2["F12"] = (f"{sum(r['cre_pd_2027_pct'] for r in rtab)/7.0:.3f}", False)
    cached_s2["G12"] = (f"{sum(r['total_el_bps'] for r in rtab)/7.0:.2f}", False)
    cached_s2["H12"] = (f"{sum(r['net_spread_2027_bps'] for r in rtab)/7.0:.2f}", False)
    cached_s2["L12"] = (f"{sum(r['allocated_sleeve_sekm'] for r in rtab):.1f}", False)

    _style_table(
        ws1, 4, sum_headers, sum_rows,
        [11, 24, 17, 15, 15, 15, 15, 20, 8, 14, 17, 20],
        num_fmts={3: "0.0", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.00", 8: "0.00", 9: "0", 12: "#,##0.0"},
        hi_rows={0, 1, 2}, run_rows={3}, total_last=True,
    )
    ws1["A14"] = (
        f"Source: book_parameters_2027.xlsx (DESK_MARGINS, SLEEVE_WEIGHTS_LGD) and closed 2022-2026 archives. "
        f"Nearest member margin-to-spread ratio across the 54-specification family is {fig['min_margin_to_spread_ratio']:.2f}x."
    )
    ws1["A14"].font = f_note

    # -------------------------------------------------------------------------
    # Sheet 3: WC_Cycle_Book (Archive 1)
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("WC_Cycle_Book")
    ws2["A1"] = "Working-Capital Overdraft Book: 2027 12-Month PD (%) via Cycle-Rebuilt Clearing Accruals"
    ws2["A1"].font = f_title
    f1d = fal["F1_wc_accrual_gap_pp"]
    ws2["A2"] = (
        f"Probit GLM on cycle-rebuilt peak utilization u_rebuilt = u_snap + a_sup + a_tax, UC score, equity ratio, and "
        f"M_2027 = 0.00. Closed-book conservation slope d(u_snap)/d(a_accrued) = {d1['cons_slope']:.3f} (theory -1.000); "
        f"matched-band (0.20<=u_snap<=0.80) high-vs-low accrual default gap: observed {f1d['obs']:.2f} pp vs model {f1d['golden']:.2f} pp."
    )
    ws2["A2"].font = f_note

    c1_rows = []
    cs1 = d1["cycle_summary"]
    for rec in rtab:
        r = rec["region_code"]
        c = cs1[r]
        c1_rows.append([
            r, rec["region_name"], rec["wc_pd_2027_pct"],
            rec["wc_band_pct"][0], rec["wc_band_pct"][1],
            c["n_active_2026q4"], c["u_snap_mean"], c["a_tot_mean"], c["u_rebuilt_mean"],
            c["s_sup_mean_days"], c["s_tax_mean_days"],
            rt["reflex"]["wc"][r], rt["rigorous"]["wc"][r], rt["ofs_S1"]["wc"][r], rt["sup_only_S1"]["wc"][r],
        ])
    _style_table(
        ws2, 4,
        ["Desk Code", "Regional Desk", "2027 WC PD (%)", "Band Low (%)", "Band High (%)",
         "Active Lines", "Mean u_snap", "Mean Accrued a_tot", "Mean Rebuilt u",
         "Mean s_sup (d)", "Mean s_tax (d)",
         "Face-Value Logit (%)", "Annual Flows FE (%)", "Elapsed-Days (%)", "Supplier-Only (%)"],
        c1_rows, [11, 14, 15, 13, 13, 12, 13, 17, 15, 14, 14, 18, 18, 16, 17],
        num_fmts={
            3: "0.000", 4: "0.000", 5: "0.000", 6: "#,##0",
            7: "0.000", 8: "0.000", 9: "0.000", 10: "0.0", 11: "0.0",
            12: "0.000", 13: "0.000", 14: "0.000", 15: "0.000",
        },
        hi_rows={0, 4},
    )

    # -------------------------------------------------------------------------
    # Sheet 4: Term_Loan_Book (Archive 2)
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Term_Loan_Book")
    ws3["A1"] = "Active SME Term-Loan Portfolio: 2027 12-Month PD (%) via 4-State HMM Deconvolution"
    ws3["A1"].font = f_title
    f2d = fal["F2_tl_ck_excess_diag_pp"]
    ws3["A2"] = (
        f"Latent 4-state transition T4 and latent grade PDs {d2['d_latent_pct']}% fitted on 2022-2025 cohorts; desk-specific "
        f"2026 symmetric ordinal noise fitted on 256 four-quarter paths. Chapman-Kolmogorov 2-step excess (LNK/JNK): "
        f"observed {f2d['obs']:.2f} pp vs model {f2d['golden']:.2f} pp; symmetric beats Gaussian-binned by {d2['sf11_delta_ll_all7']:.2f} LL pts across 7 desks."
    )
    ws3["A2"].font = f_note

    c2_rows = []
    for rec in rtab:
        r = rec["region_code"]
        c2_rows.append([
            r, rec["region_name"], rec["tl_pd_2027_pct"],
            rec["tl_band_pct"][0], rec["tl_band_pct"][1],
            d2["eps_2026_hats"][r], d2["p1_diag_pct"][r], d2["ck_obs_pp"][r], d2["ck_golden_pp"][r],
            rt["reflex"]["tl"][r], rt["rigorous"]["tl"][r], rt["ofs_S2"]["tl"][r],
        ])
    _style_table(
        ws3, 4,
        ["Desk Code", "Regional Desk", "2027 TL PD (%)", "Band Low (%)", "Band High (%)",
         "2026 Noise eps_hat", "2026 diag(P1) (%)", "Obs CK Excess (pp)", "HMM CK Excess (pp)",
         "Empirical Q4 (%)", "4Q Lagged Logit (%)", "4Q Median Grade (%)"],
        c2_rows, [11, 14, 15, 13, 13, 17, 16, 17, 17, 17, 19, 19],
        num_fmts={
            3: "0.000", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.0",
            8: "0.000", 9: "0.000", 10: "0.000", 11: "0.000", 12: "0.000",
        },
        hi_rows={1, 6},
    )

    # -------------------------------------------------------------------------
    # Sheet 5: CRE_SPV_Book (Archive 3)
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("CRE_SPV_Book")
    ws4["A1"] = "Commercial Real Estate SPV Book: 2027 12-Month PD (%) Under Parent Pre-Maturity Walls"
    ws4["A1"].font = f_title
    f3d = fal["F3_cre_premat_gap_pp"]
    ws4["A2"] = (
        f"Joint Gaussian lead-time kernel MLE (peak mu={d3['mu_q_hat']:.2f} quarters, log-likelihood gain "
        f"{d3['delta_ll_over_spv']:.2f}, LR statistic {d3['lr_stat_over_spv']:,.2f} over standalone SPV) "
        f"on parent unrefinanced debt maturities across dq=1..8. Closed 2022-25 next-year Q1-Q3 vs same-year Q1-Q2 shortfall gap: "
        f"observed {f3d['obs']:.2f} pp vs model {d3['f3_golden_2dp']:.2f} pp (same-year model {f3d['rigorous']:.2f} pp)."
    )
    ws4["A2"].font = f_note

    c3_rows = []
    for rec in rtab:
        r = rec["region_code"]
        ws_r = d3["wall_summary"][r]
        c3_rows.append([
            r, rec["region_name"], rec["cre_pd_2027_pct"],
            rec["cre_band_pct"][0], rec["cre_band_pct"][1],
            ws_r["n_spv_2026q4"], ws_r["share_q12_2027_shortfall_pct"], ws_r["share_q1_q3_2028_shortfall_pct"],
            rt["reflex"]["cre"][r], rt["rigorous"]["cre"][r], rt["ofs_S3"]["cre"][r],
        ])
    _style_table(
        ws4, 4,
        ["Desk Code", "Regional Desk", "2027 CRE PD (%)", "Band Low (%)", "Band High (%)",
         "Performing SPVs", "Q1-Q2 2027 Wall (%)", "Q1-Q3 2028 Wall (%)",
         "Standalone SPV (%)", "Same-Year 2027 (%)", "Raw 24m Debt (%)"],
        c3_rows, [11, 14, 16, 13, 13, 16, 19, 19, 18, 18, 17],
        num_fmts={
            3: "0.000", 4: "0.000", 5: "0.000", 6: "#,##0", 7: "0.0", 8: "0.0",
            9: "0.000", 10: "0.000", 11: "0.000",
        },
        hi_rows={2, 5},
    )

    # -------------------------------------------------------------------------
    # Sheet 6: Model_Checks (Closed-archive consistency + stress perturbations)
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("Model_Checks")
    ws5["A1"] = f"Closed-Archive Empirical Consistency and Stress Checks ({WD.BRIEF_CODE} Sec 4.1)"
    ws5["A1"].font = f_title
    g_comp = fal["composite_mae_pp"]["golden"]
    f_rows = [
        ["Observed Historical Archive Statistic", f1d["obs"], f2d["obs"], f3d["obs"], 0.0, "Closed-archive empirical target"],
        ["Adopted three latent credit models", f1d["golden"], f2d["golden"], f3d["golden"], g_comp, "PASS (lowest error across all 3 archives)"],
        ["Standard scorecards + annual flows / 4Q lag / same-yr CRE", f1d["rigorous"], f2d["rigorous"], f3d["rigorous"], fal["composite_mae_pp"]["rigorous"], f"REFUTED ({fal['composite_mae_pp']['rigorous']/g_comp:.1f}x higher MAE)"],
        ["Single-book baseline scorecards (u_snap / Q4 / SPV)", f1d["reflex"], f2d["reflex"], f3d["reflex"], fal["composite_mae_pp"]["reflex"], f"REFUTED ({fal['composite_mae_pp']['reflex']/g_comp:.1f}x higher MAE)"],
        ["Direct raw historical regional averages", f1d["direct"], f2d["direct"], f3d["direct"], fal["composite_mae_pp"]["direct"], f"REFUTED ({fal['composite_mae_pp']['direct']/g_comp:.1f}x higher MAE)"],
        ["Partial fixes (elapsed days / median grade / raw 24m debt)", f1d["one_fact"], f2d["one_fact"], f3d["one_fact"], fal["composite_mae_pp"]["one_fact"], f"REFUTED ({fal['composite_mae_pp']['one_fact']/g_comp:.1f}x higher MAE)"],
        ["Over-corrected extrapolations", f1d["generous"], f2d["generous"], f3d["generous"], fal["composite_mae_pp"]["generous"], f"REFUTED ({fal['composite_mae_pp']['generous']/g_comp:.1f}x higher MAE)"],
    ]
    _style_table(
        ws5, 3,
        ["Modeling Approach", "WC Accrual Gap (pp)", "TL CK 2-Step Excess (pp)",
         "CRE Pre-Mat Gap (pp)", "Composite MAE (pp)", "Archive Verification Verdict"],
        f_rows, [48, 21, 23, 21, 19, 32],
        num_fmts={2: "0.00", 3: "0.00", 4: "0.00", 5: "0.000"},
        hi_rows={1},
    )

    ws5["A13"] = f"Channel Stress Perturbations (+/-10%) and {fig['cartesian_variant_count']:,}-Specification Stability Summary"
    ws5["A13"].font = f_sub
    p_rows = [
        [p["input"], ", ".join(p["answer"]), p["top3_gap_bps"], "UNCHANGED" if p["answer"] == fig["call_top3"] else "FLIP"]
        for p in fig["perturbations"]
    ]
    p_rows.append([
        f"Full 15 x 13 x 13 Cross-Book Grid ({fig['cartesian_variant_count']:,} specs)",
        ", ".join(fig["call_top3"]),
        fig["cartesian_min_top3_gap_bps"],
        f"{fig['cartesian_flips']} FLIPS",
    ])
    _style_table(
        ws5, 14,
        ["Stress / Stability Test", "Funded Top-3 Slate", "Min 3rd-vs-4th Gap (bps)", "Call Stability"],
        p_rows, [48, 24, 24, 22],
        num_fmts={3: "0.00"},
        hi_rows={6},
        freeze=False,
    )

    # -------------------------------------------------------------------------
    # Sheet 7: Method_Comparisons (Alternative paths + 41 single-book specs)
    # -------------------------------------------------------------------------
    ws6 = wb.create_sheet("Method_Comparisons")
    ws6["A1"] = "Regional Net Credit Spreads Across Alternative Analytical Paths and Single-Book Specifications"
    ws6["A1"].font = f_title
    route_labels = [
        ("golden", "Adopted three latent credit models"),
        ("rigorous", "Standard scorecards (annual WC flows + 4Q TL lag + same-yr CRE)"),
        ("reflex", "Baseline scorecards (u_snap WC + Q4 TL + standalone CRE)"),
        ("direct", "Raw 2022-2025 historical regional averages"),
        ("calibrated", "Latest closed-year recalibrated scorecards"),
        ("cutoff", "Rule-of-thumb threshold adjustments"),
        ("generous", "Over-corrected adjustments (full batch / uniform eps=0.66 / 2.2x gap)"),
        ("S1_dropped", "WC accrual rebuild omitted alone"),
        ("S2_dropped", "TL HMM deconvolution omitted alone"),
        ("S3_dropped", "CRE 2028 parent maturity kernel omitted alone"),
        ("S1+S2_dropped", "Both WC and TL corrections omitted"),
        ("S1+S3_dropped", "Both WC and CRE corrections omitted"),
        ("S2+S3_dropped", "Both TL and CRE corrections omitted"),
        ("ofs_S1", "WC partial fix: raw elapsed days without accrual rate"),
        ("sup_only_S1", "WC partial fix: supplier accrual rebuilt, VAT omitted"),
        ("ofs_S2", "TL partial fix: 4-quarter rounded median grade"),
        ("ofs_S3", "CRE partial fix: raw 24-month parent debt / assets"),
    ]
    r_rows = []
    for rk, rlbl in route_labels:
        rd = rt[rk]
        call_s = ", ".join(rd["call"]) if rd["call"] else "NONE"
        r_rows.append([rlbl] + [rd["net_spread_bps"][r] for r in REGIONS] + [call_s])
    _style_table(
        ws6, 3,
        ["Analytical Path"] + [f"{r} (bps)" for r in REGIONS] + ["Top-3 Funded Slate"],
        r_rows, [50] + [11] * 7 + [20],
        num_fmts={ci: "0.00" for ci in range(2, 9)},
        hi_rows={0},
    )

    spec_start = 3 + len(r_rows) + 3
    ws6.cell(spec_start - 1, 1, "Single-Book Estimator Specifications (15 WC + 13 TL + 13 CRE = 41 Specifications; PD %)")
    ws6.cell(spec_start - 1, 1).font = f_sub
    book_lbl = {"step1": "WC Book", "step2": "TL Book", "step3": "CRE Book"}
    vb_rows = [
        [book_lbl[item["step"]], item["name"]] + [item["values"][r] for r in REGIONS]
        for item in fig["single_step_variants"]
    ]
    _style_table(
        ws6, spec_start,
        ["Sub-Book", "Specification"] + [f"{r} PD (%)" for r in REGIONS],
        vb_rows, [14, 34] + [11] * 7,
        num_fmts={ci: "0.000" for ci in range(3, 10)},
        freeze=False,
    )

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)
    _inject_cached(out_path, {
        "xl/worksheets/sheet1.xml": cached_s1,
        "xl/worksheets/sheet2.xml": cached_s2,
    })

    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["modelling_head"][0],
        last_by=WD.PERSONAS["ccro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Svealand 2027 SME Credit Allocation and PD Workbook",
        excel=True,
        company=WD.ORG_NAME,
    )
    return out_path


def _make_spread_chart_png(fig):
    rows = list(reversed(fig["region_table"]))
    labels = [f"{r['region_code']} ({r['region_name']})" for r in rows]
    ns = np.array([r["net_spread_2027_bps"] for r in rows])
    sp = np.array([r["family_spread_bps"] for r in rows])
    cols = [
        "#1B365D" if r["funding_decision"] == "FUND" else ("#2A7B88" if r["funding_decision"] == "RUNNER_UP" else "#94A3B8")
        for r in rows
    ]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(9.2, 4.4), dpi=180)
    y = np.arange(len(rows))
    ax.barh(y, ns, height=0.56, color=cols, xerr=sp, error_kw={"ecolor": "#334155", "capsize": 3, "lw": 1.1})
    ax.axvline(200.0, color="#B91C1C", linestyle="--", linewidth=1.6, label="SKH-2027-CAF 200 bps Screen")

    for yi, r in enumerate(rows):
        tag = "  [FUND SEK 300M]" if r["funding_decision"] == "FUND" else ("  [Runner-Up]" if r["funding_decision"] == "RUNNER_UP" else "  [Decline]")
        ax.text(
            r["net_spread_2027_bps"] + r["family_spread_bps"] + 4.5, yi,
            f"{r['net_spread_2027_bps']:.2f} bps{tag}",
            va="center", fontsize=8.5,
            fontweight="bold" if r["funding_decision"] == "FUND" else "normal",
            color="#1B365D" if r["funding_decision"] == "FUND" else "#334155",
        )

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.2, fontweight="bold")
    ax.set_xlim(0, 395)
    ax.set_xlabel("2027 Risk-Adjusted Net Credit Spread (bps; error bars show 54-specification max spread)", fontsize=8.8)
    ax.set_title(
        f"Uppsala, Linkoping, and Malmo Lead 2027 Net Credit Spreads by {fig['golden_top3_gap_bps']:.2f} bps Over Runner-Up Umea",
        fontsize=10.0, fontweight="bold", pad=10, color="#1B365D",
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


def _make_channel_comparison_png(fig, step_idx):
    rt = fig["routes"]
    regs = [r["region_code"] for r in fig["region_table"]]
    x = np.arange(len(regs))
    w = 0.26

    if step_idx == 1:
        g = [fig["step1_golden"][r] for r in regs]
        rf = [rt["reflex"]["wc"][r] for r in regs]
        rg = [rt["rigorous"]["wc"][r] for r in regs]
        title = "Working-Capital Overdraft 2027 PD (%): Cycle-Rebuilt Accruals vs Face-Value Scorecards"
        lbls = ("Adopted (Cycle-Rebuilt Probit)", "Annual Flows + FE Logit", "Face-Value u_snap Logit")
    elif step_idx == 2:
        g = [fig["step2_golden"][r] for r in regs]
        rf = [rt["reflex"]["tl"][r] for r in regs]
        rg = [rt["rigorous"]["tl"][r] for r in regs]
        title = "Active Term-Loan 2027 PD (%): 4-State HMM Deconvolution vs Observed-Grade Scorecards"
        lbls = ("Adopted (4-State HMM)", "4Q Lagged Logit", "Empirical Q4 Grades")
    else:
        g = [fig["step3_golden"][r] for r in regs]
        rf = [rt["reflex"]["cre"][r] for r in regs]
        rg = [rt["rigorous"]["cre"][r] for r in regs]
        title = "Commercial Real Estate SPV 2027 PD (%): Parent Pre-Maturity Wall vs Standalone / Same-Year"
        lbls = ("Adopted (8Q Lead-Time Kernel)", "Same-Year 2027 Shortfall", "Standalone SPV Logit")

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, ax = plt.subplots(figsize=(9.0, 3.35), dpi=180)
    ax.bar(x - w, g, width=w, color="#1B365D", label=lbls[0])
    ax.bar(x, rg, width=w, color="#2A7B88", label=lbls[1])
    ax.bar(x + w, rf, width=w, color="#C85A32", label=lbls[2])
    for xi, gv in zip(x, g):
        ax.text(xi - w, gv + 0.25, f"{gv:.2f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color="#1B365D")
    ax.set_xticks(x)
    ax.set_xticklabels(regs, fontsize=9.0, fontweight="bold")
    ax.set_ylabel("Projected 2027 12-Month PD (%)", fontsize=8.8)
    ax.set_ylim(0, max(max(g), max(rf), max(rg)) * 1.18)
    ax.set_title(title, fontsize=9.8, fontweight="bold", color="#1B365D", pad=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=7.8)
    plt.tight_layout()
    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_checks_png(fig):
    fal = fig["falsification"]["composite_mae_pp"]
    rt = fig["routes"]
    keys = ["golden", "rigorous", "direct", "one_fact", "reflex", "generous"]
    labels = ["Adopted\n(Latent)", "Annual/4Q/\nSame-Yr", "Raw Hist\nMeans", "Partial\nFixes", "Baseline\nScorecards", "Over-\nCorrected"]
    vals = [fal[k] for k in keys]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    f, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.65), dpi=180)

    open_r = ["UPP", "LNK", "MLM", "ORB", "KRL", "JNK"]
    x1 = np.arange(len(open_r))
    ax1.bar(x1 - 0.18, [rt["golden"]["net_spread_bps"][r] for r in open_r], width=0.35, color="#1B365D", label="Adopted Net Spread")
    ax1.bar(x1 + 0.18, [rt["rigorous"]["net_spread_bps"][r] for r in open_r], width=0.35, color="#C85A32", label="Standard Scorecards")
    ax1.axhline(200.0, color="#64748B", linestyle="--", linewidth=1.1)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(open_r, fontsize=8.5, fontweight="bold")
    ax1.set_ylabel("2027 Net Credit Spread (bps)", fontsize=8.5)
    ax1.set_title("Standard Scorecards Invert the Top-3 Slate", fontsize=9.4, fontweight="bold", color="#1B365D")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor="white")

    x2 = np.arange(len(keys))
    cols = ["#2A7B88"] + ["#C85A32"] * 5
    bars = ax2.bar(x2, vals, width=0.58, color=cols)
    for b, v in zip(bars, vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.4, f"{v:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels, fontsize=7.4)
    ax2.set_ylim(0, max(vals) * 1.16)
    ax2.set_ylabel("Composite Closed-Archive MAE (pp)", fontsize=8.5)
    ax2.set_title("Closed-Archive Consistency (SKH-2027-CAF Sec 4.1)", fontsize=9.4, fontweight="bold", color="#1B365D")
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
    LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)

    def _header(slide, title, snum):
        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
        bar.fill.solid()
        bar.fill.fore_color.rgb = NAVY
        bar.line.fill.background()
        tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(12.2), Inches(0.72))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(20.0)
        p.font.bold = True
        p.font.color.rgb = NAVY
        ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.2), Inches(0.28))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Svealand Kredit- och Handelsbank AB  |  {WD.BRIEF_CODE} Board of Directors  |  Books Close 31 Dec 2026  |  Slide {snum} of 6"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _callout(slide, left, top, width, height, text, bold_prefix=None):
        box = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.14)
        tf.margin_right = Inches(0.14)
        tf.margin_top = Inches(0.08)
        p = tf.paragraphs[0]
        if bold_prefix:
            r0 = p.add_run()
            r0.text = bold_prefix
            r0.font.name = "Calibri"
            r0.font.size = Pt(11.0)
            r0.font.bold = True
            r0.font.color.rgb = NAVY
        r1 = p.add_run()
        r1.text = text
        r1.font.name = "Calibri"
        r1.font.size = Pt(11.0)
        r1.font.color.rgb = TEXT

    rtab = fig["region_table"]
    fal = fig["falsification"]
    d1, d2, d3 = fig["step1_diag"], fig["step2_diag"], fig["step3_diag"]
    g1, g2, g3 = fig["step1_golden"], fig["step2_golden"], fig["step3_golden"]
    rt = fig["routes"]

    # Slide 1: Executive Allocation Recommendation
    s1 = prs.slides.add_slide(blank)
    _header(
        s1,
        f"Fund Uppsala, Linkoping, and Malmo (SEK 300M Each); Name Umea Closest Runner-Up",
        1,
    )
    _callout(
        s1, 0.55, 1.02, 12.2, 0.92,
        f"Place the full SEK 900.0 million 2027 SME expansion budget across Uppsala (UPP, {rtab[0]['net_spread_2027_bps']:.2f} bps), "
        f"Linkoping (LNK, {rtab[1]['net_spread_2027_bps']:.2f} bps), and Malmo (MLM, {rtab[2]['net_spread_2027_bps']:.2f} bps), "
        f"keeping Umea (UME, {rtab[3]['net_spread_2027_bps']:.2f} bps) as closest runner-up (+{fig['golden_top3_gap_bps']:.2f} bps Top-3 clearance) "
        f"and declining Orebro (ORB, {rtab[4]['net_spread_2027_bps']:.2f}), Karlstad (KRL, {rtab[5]['net_spread_2027_bps']:.2f}), "
        f"and Jonkoping (JNK, {rtab[6]['net_spread_2027_bps']:.2f}).",
        bold_prefix="Board Call: ",
    )
    s1.shapes.add_picture(_make_spread_chart_png(fig), Inches(1.25), Inches(2.08), width=Inches(10.8))

    # Slide 2: Working-Capital Overdraft Risk (Step 1)
    s2 = prs.slides.add_slide(blank)
    _header(
        s2,
        f"Working-Capital Overdrafts: Clearing-Cycle Accruals Separate Uppsala ({g1['UPP']:.3f}%) from Orebro ({g1['ORB']:.3f}%)",
        2,
    )
    s2.shapes.add_picture(_make_channel_comparison_png(fig, 1), Inches(1.45), Inches(1.06), width=Inches(10.4))
    _callout(
        s2, 0.55, 4.95, 12.2, 1.92,
        f"Year-end net overdraft balances omit off-ledger trade-supplier and Skatteverket VAT payables accrued since each borrower's "
        f"last clearing date (closed-book conservation slope d(u_snap)/d(a_accrued) = {d1['cons_slope']:.3f}). Late-December cleared "
        f"Uppsala shows high face-value u_snap ({d1['cycle_summary']['UPP']['u_snap_mean']:.3f}) despite low rebuilt leverage "
        f"({d1['cycle_summary']['UPP']['u_rebuilt_mean']:.3f}, PD {g1['UPP']:.3f}%), whereas mid-October cleared high-turnover Orebro "
        f"shows low u_snap ({d1['cycle_summary']['ORB']['u_snap_mean']:.3f}) despite stretched rebuilt leverage "
        f"({d1['cycle_summary']['ORB']['u_rebuilt_mean']:.3f}, PD {g1['ORB']:.3f}%). Matched closed-book accrual gap is "
        f"{fal['F1_wc_accrual_gap_pp']['obs']:.2f} pp vs model {fal['F1_wc_accrual_gap_pp']['golden']:.2f} pp "
        f"(annual-flow scorecard {fal['F1_wc_accrual_gap_pp']['rigorous']:.2f} pp; face-value {fal['F1_wc_accrual_gap_pp']['reflex']:.2f} pp).",
        bold_prefix="Archive 1 Risk Case: ",
    )

    # Slide 3: Active SME Term-Loan Risk (Step 2)
    s3 = prs.slides.add_slide(blank)
    _header(
        s3,
        f"Active SME Term Loans: 4-State HMM Deconvolution Separates Linkoping ({g2['LNK']:.3f}%) from Jonkoping ({g2['JNK']:.3f}%)",
        3,
    )
    s3.shapes.add_picture(_make_channel_comparison_png(fig, 2), Inches(1.45), Inches(1.06), width=Inches(10.4))
    _callout(
        s3, 0.55, 4.95, 12.2, 1.92,
        f"Across 2022 to 2025, 1-step quarterly rating retention averaged {d2['hist_p1_diag_pct']:.1f}% uniformly. In 2026, retention "
        f"collapsed to {d2['p1_diag_pct']['LNK']:.1f}% at Linkoping (eps_hat {d2['eps_2026_hats']['LNK']:.3f}) and "
        f"{d2['p1_diag_pct']['JNK']:.1f}% at Jonkoping (eps_hat {d2['eps_2026_hats']['JNK']:.3f}), leaking clean Linkoping loans "
        f"upward and distressed Jonkoping loans inward from G4. Joint 4-state HMM deconvolution matches the Chapman-Kolmogorov 2-step "
        f"diagonal excess ({fal['F2_tl_ck_excess_diag_pp']['golden']:.2f} pp vs observed {fal['F2_tl_ck_excess_diag_pp']['obs']:.2f} pp) "
        f"and beats Gaussian-binned emission by {d2['sf11_delta_ll_all7']:.2f} log-likelihood points across all seven desks.",
        bold_prefix="Archive 2 Risk Case: ",
    )

    # Slide 4: Commercial Real Estate SPV Risk (Step 3)
    s4 = prs.slides.add_slide(blank)
    _header(
        s4,
        f"Commercial Real Estate SPVs: 2028 Parent Maturity Walls Separate Malmo ({g3['MLM']:.3f}%) from Karlstad ({g3['KRL']:.3f}%)",
        4,
    )
    s4.shapes.add_picture(_make_channel_comparison_png(fig, 3), Inches(1.45), Inches(1.06), width=Inches(10.4))
    _callout(
        s4, 0.55, 4.95, 12.2, 1.92,
        f"In closed 2022 to 2025 SPV cohorts, exposures whose parent faces a >=12% unrefinanced next-year Q1-Q3 maturity shortfall "
        f"defaulted at {d3['hist_next_q1q3_obs_pd_pct']:.2f}% vs {d3['hist_curr_q1q2_obs_pd_pct']:.2f}% for performing SPVs with "
        f"survived same-year Q1-Q2 maturities ({fal['F3_cre_premat_gap_pp']['obs']:.2f} pp gap; Gaussian kernel peaks at "
        f"{d3['mu_q_hat']:.2f} quarters, log-likelihood gain {d3['delta_ll_over_spv']:.2f}, LR statistic {d3['lr_stat_over_spv']:,.2f}). "
        f"On active Dec-2026 SPVs, Malmo concentrates in survived Q1-Q2 2027 walls ({d3['wall_summary']['MLM']['share_q12_2027_shortfall_pct']:.1f}%, "
        f"PD {g3['MLM']:.3f}%), whereas Karlstad faces heavy Q1-Q3 2028 bond walls ({d3['wall_summary']['KRL']['share_q1_q3_2028_shortfall_pct']:.1f}%, PD {g3['KRL']:.3f}%).",
        bold_prefix="Archive 3 Risk Case: ",
    )

    # Slide 5: Model Checks & Robustness
    s5 = prs.slides.add_slide(blank)
    _header(
        s5,
        f"Closed-Archive Consistency ({fal['composite_mae_pp']['golden']:.3f} pp MAE) and Zero Flips Across All {fig['cartesian_variant_count']:,} Specifications",
        5,
    )
    s5.shapes.add_picture(_make_checks_png(fig), Inches(1.15), Inches(1.06), width=Inches(11.0))
    _callout(
        s5, 0.55, 5.25, 12.2, 1.62,
        f"Standard single-book scorecards fail all three closed-archive diagnostics by 14x to 22x (composite MAE "
        f"{fal['composite_mae_pp']['rigorous']:.2f} pp rigorous and {fal['composite_mae_pp']['reflex']:.2f} pp baseline vs "
        f"{fal['composite_mae_pp']['golden']:.3f} pp adopted) and invert the slate to Jonkoping, Karlstad, and Orebro. Across all "
        f"15 x 13 x 13 = {fig['cartesian_variant_count']:,} cross-book specification combinations, 0 flip the funded slate "
        f"(min 3rd-vs-4th clearance {fig['cartesian_min_top3_gap_bps']:.2f} bps), and all 6 +/-10% channel stress checks hold.",
        bold_prefix="Validation Summary: ",
    )

    # Slide 6: Final Regional Decision & Runner-Up Schedule
    s6 = prs.slides.add_slide(blank)
    _header(s6, "2027 Regional SME Capital Allocation Schedule and Governance Sign-Off", 6)

    tbl_shape = s6.shapes.add_table(8, 10, Inches(0.55), Inches(1.15), Inches(12.2), Inches(4.25))
    tbl = tbl_shape.table
    headers = ["Rank", "Desk", "Region", "Margin", "WC PD", "TL PD", "CRE PD", "Net Spread", "Decision", "Sleeve"]
    col_w = [0.65, 0.80, 1.45, 1.05, 1.05, 1.05, 1.10, 1.40, 1.85, 1.80]
    for ci, w_in in enumerate(col_w):
        tbl.columns[ci].width = Inches(w_in)

    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = htxt
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Calibri"
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for ri_idx, rec in enumerate(rtab, start=1):
        vals = [
            str(rec["rank"]),
            rec["region_code"],
            rec["region_name"],
            f"{rec['margin_2027_bps']:.1f}",
            f"{rec['wc_pd_2027_pct']:.3f}%",
            f"{rec['tl_pd_2027_pct']:.3f}%",
            f"{rec['cre_pd_2027_pct']:.3f}%",
            f"{rec['net_spread_2027_bps']:.2f} bps",
            rec["funding_decision"],
            f"SEK {rec['allocated_sleeve_sekm']:.1f}M" if rec["allocated_sleeve_sekm"] > 0 else "SEK 0.0M",
        ]
        bg = RGBColor(0xE6, 0xF4, 0xEA) if rec["funding_decision"] == "FUND" else (
            RGBColor(0xEB, 0xF3, 0xFA) if rec["funding_decision"] == "RUNNER_UP" else (
                RGBColor(0xF8, 0xFA, 0xFC) if ri_idx % 2 == 0 else RGBColor(0xFF, 0xFF, 0xFF)
            )
        )
        for ci, v in enumerate(vals):
            cell = tbl.cell(ri_idx, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = v
            p.alignment = PP_ALIGN.RIGHT if ci in (3, 4, 5, 6, 7, 9) else (PP_ALIGN.CENTER if ci in (0, 1, 8) else PP_ALIGN.LEFT)
            p.font.name = "Calibri"
            p.font.size = Pt(10.0)
            p.font.bold = rec["funding_decision"] == "FUND" and ci in (1, 2, 7, 8, 9)
            p.font.color.rgb = NAVY if rec["funding_decision"] == "FUND" else TEXT

    _callout(
        s6, 0.55, 5.65, 12.2, 1.18,
        f"All regional numbers reconcile identically across regional_pd_and_spread_2027.csv, svealand_sme_allocation_2027.xlsx, "
        f"and this Board deck from the frozen 12 January 2027 archive under {WD.BRIEF_CODE}. Prepared by "
        f"{WD.PERSONAS['modelling_head'][0]} ({WD.PERSONAS['modelling_head'][1]}) for {WD.PERSONAS['ccro'][0]} "
        f"({WD.PERSONAS['ccro'][1]}) and {WD.PERSONAS['audit_head'][0]} ({WD.PERSONAS['audit_head'][1]}).",
        bold_prefix="Reconciliation and Sign-Off: ",
    )

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[GF["pptx"]]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PERSONAS["modelling_head"][0],
        last_by=WD.PERSONAS["ccro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Svealand 2027 SME Credit Committee Allocation Briefing",
        company=WD.ORG_NAME,
    )
    return out_path


def build_deliverables(golden_dir=WD.GOLDEN_DIR, zip_out=None):
    os.makedirs(golden_dir, exist_ok=True)
    # Remove any stale files so golden/ holds strictly the 3 requested deliverables
    expected = set(GF.values())
    for fn in os.listdir(golden_dir):
        if fn not in expected:
            p = os.path.join(golden_dir, fn)
            if os.path.isfile(p):
                os.remove(p)

    fig = _load_figures()
    p_csv = _write_csv(golden_dir, fig)
    p_xlsx = _write_xlsx(golden_dir, fig)
    p_pptx = _write_pptx(golden_dir, fig)

    fallback = {
        GF["csv"]: WD.GOLDEN_STAMPS[GF["csv"]][1],
    }
    postprocess.own_mtimes(golden_dir, fallback)

    if zip_out is None:
        zip_out = os.path.join(WD.TASK_DIR, WD.GOLDEN_ZIP_NAME)
    postprocess.zip_folder(golden_dir, zip_out, zone="Europe/Stockholm")
    return [p_csv, p_xlsx, p_pptx], zip_out


if __name__ == "__main__":
    paths, zpath = build_deliverables()
    print("Golden deliverables built:", [os.path.basename(p) for p in paths], "->", zpath)
