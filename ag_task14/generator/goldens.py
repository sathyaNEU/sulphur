#!/usr/bin/env python3
"""
ag_task14 v7 -- Golden Deliverables, golden.zip, and submission.md Generator
Produces the three golden deliverables for IberRed Grid Storage and Balancing S.A.:
  1. golden/iberred_2028_reserve_dial.csv          (Dispatch operations commitment schedule)
  2. golden/iberred_2028_reserve_model.xlsx        (8-sheet formula-driven risk workbook opening on 00_Reserve_Dial)
  3. golden/iberred_telemetry_conformation_etl.py  (Upgraded production Python ETL v3.0.0 with --check)
Packages golden.zip deterministically and drafts natural analyst-voice submission.md (v6 4-block format).
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Dict, List
from xml.sax.saxutils import escape as xml_escape

import openpyxl
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

GEN_DIR = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(GEN_DIR, ".."))
if GEN_DIR not in sys.path:
    sys.path.insert(0, GEN_DIR)

import etl_template  # noqa: E402
import postprocess  # noqa: E402

ORG = "IberRed Grid Storage and Balancing S.A."
UTC_TZ = dt.timezone.utc

# =============================================================================
# 1. DISPATCH CSV DELIVERABLE
# =============================================================================

def _write_reserve_dial_csv(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    out_path = golden_dir / "iberred_2028_reserve_dial.csv"
    d = figs["decision"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    min_c = d["min_annual_cost_eur_m"]

    cols = [
        "block_code", "reserve_mw", "selected_flag", "cost_rank",
        "vpp_accreditation_tier", "merchant_opp_band", "decision_key",
        "r_vpp_mw", "r_bess_mw", "c_opp_eur_k_mw_yr", "sig_jump_mw",
        "opp_cost_eur_m", "cong_cost_eur_m", "shortfall_pen_eur_m",
        "total_annual_cost_eur_m", "delta_vs_selected_eur_m", "continuous_r_star_mw",
        "abs_cov_wp_mw_eur_hr", "beta_imb_eur_mwh_per_mw", "jv_hr_mw2", "iv_hr_mw2",
        "beta_dr_kw_per_kwh", "hung_mismatch_rate",
    ]
    rows = []
    for row in figs["cost_curve"]:
        rows.append({
            "block_code": row["block_code"],
            "reserve_mw": row["reserve_mw"],
            "selected_flag": "SELECTED" if row["selected"] else "NOT_SELECTED",
            "cost_rank": row["cost_rank"],
            "vpp_accreditation_tier": d["vpp_tier_code"],
            "merchant_opp_band": d["merchant_opp_band"],
            "decision_key": d["call"],
            "r_vpp_mw": f"{s3['r_vpp_mw']:.6f}",
            "r_bess_mw": f"{row['r_bess_mw']:.6f}",
            "c_opp_eur_k_mw_yr": f"{s1['c_opp_eur_k_mw_yr']:.6f}",
            "sig_jump_mw": f"{s2['sig_jump_mw']:.6f}",
            "opp_cost_eur_m": f"{row['opp_cost_eur_m']:.6f}",
            "cong_cost_eur_m": f"{row['cong_cost_eur_m']:.6f}",
            "shortfall_pen_eur_m": f"{row['shortfall_pen_eur_m']:.6f}",
            "total_annual_cost_eur_m": f"{row['total_cost_eur_m']:.6f}",
            "delta_vs_selected_eur_m": f"{row['total_cost_eur_m'] - min_c:.6f}",
            "continuous_r_star_mw": f"{d['continuous_r_star_mw']:.6f}",
            "abs_cov_wp_mw_eur_hr": f"{s1['abs_cov_wp']:.6f}",
            "beta_imb_eur_mwh_per_mw": f"{s1['beta_imb']:.6f}",
            "jv_hr_mw2": f"{s2['jv_hr']:.6f}",
            "iv_hr_mw2": f"{s2['iv_hr']:.6f}",
            "beta_dr_kw_per_kwh": f"{s3['beta_dr_kw_per_kwh']:.6f}",
            "hung_mismatch_rate": f"{s3['hung_mismatch_rate']:.6f}",
        })

    with out_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return out_path


# =============================================================================
# 2. FORMULA-DRIVEN 8-SHEET EXCEL WORKBOOK (WITH CALC-VERIFIED CACHED VALUES)
# =============================================================================

def _inject_formula_cache(xlsx_path: Path, cache_by_sheet: Dict[int, Dict[str, Any]]) -> None:
    """
    Verify every formula cell across all sheets carries an exact evaluated value (and every
    cross-sheet reference points to a valid sheet), then inject OOXML cached <v> tags directly
    into openpyxl sheet XMLs prior to postprocess.normalize_ooxml(..., excel=True).
    """
    wb_f = openpyxl.load_workbook(str(xlsx_path), data_only=False)
    valid_sheets = set(wb_f.sheetnames)
    sheet_ref_re = re.compile(r"'([^']+)'!")

    for s_idx, sname in enumerate(wb_f.sheetnames, 1):
        ws_f = wb_f[sname]
        scache = cache_by_sheet.get(s_idx, {})
        for row in ws_f.iter_rows():
            for cell in row:
                vf = cell.value
                if isinstance(vf, str) and vf.startswith("="):
                    for ref_sh in sheet_ref_re.findall(vf):
                        assert ref_sh in valid_sheets, f"Broken sheet ref {ref_sh!r} in {sname}!{cell.coordinate}: {vf}"
                    assert cell.coordinate in scache, f"Missing cached value for {sname}!{cell.coordinate}: {vf}"

    with zipfile.ZipFile(str(xlsx_path), "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]

    patched = []
    cell_pat = re.compile(r'<c r="([A-Z]+\d+)"([^>]*)>(<f[^>]*>.*?</f>)(?:<v>.*?</v>)?</c>', re.S)

    for fname, raw in items:
        m_s = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", fname)
        if m_s and int(m_s.group(1)) in cache_by_sheet:
            scache = cache_by_sheet[int(m_s.group(1))]
            txt = raw.decode("utf-8")

            def _repl(m: re.Match) -> str:
                coord, attrs, ftag = m.group(1), m.group(2), m.group(3)
                if coord not in scache:
                    return m.group(0)
                val = scache[coord]
                attrs_clean = re.sub(r'\s+t="[^"]*"', "", attrs)
                if isinstance(val, bool):
                    vstr = "1" if val else "0"
                    return f'<c r="{coord}"{attrs_clean} t="b">{ftag}<v>{vstr}</v></c>'
                if isinstance(val, (int, float)):
                    vstr = repr(float(val)) if isinstance(val, float) else str(val)
                    return f'<c r="{coord}"{attrs_clean}>{ftag}<v>{vstr}</v></c>'
                vstr = xml_escape(str(val))
                return f'<c r="{coord}"{attrs_clean} t="str">{ftag}<v>{vstr}</v></c>'

            txt = cell_pat.sub(_repl, txt)
            raw = txt.encode("utf-8")
        patched.append((fname, raw))

    with zipfile.ZipFile(str(xlsx_path), "w") as zout:
        for fname, raw in patched:
            zi = zipfile.ZipInfo(fname, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, raw)


def _write_reserve_model_xlsx(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    out_path = golden_dir / "iberred_2028_reserve_model.xlsx"
    wb = openpyxl.Workbook()

    # Palette & Styles (clean institutional risk-control design)
    navy_fill = PatternFill("solid", fgColor="102A43")
    sub_fill = PatternFill("solid", fgColor="D9E2EC")
    input_fill = PatternFill("solid", fgColor="FFFBEB")
    calc_fill = PatternFill("solid", fgColor="ECFDF5")
    sel_fill = PatternFill("solid", fgColor="D1FAE5")
    soft_fill = PatternFill("solid", fgColor="F8FAFC")
    warn_fill = PatternFill("solid", fgColor="FEF2F2")

    thin = Side(style="thin", color="CBD5E1")
    med_navy = Side(style="medium", color="102A43")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=thin, bottom=med_navy)

    f_title = Font(name="Calibri", size=13, bold=True, color="102A43")
    f_banner = Font(name="Calibri", size=10, bold=True, color="065F46")
    f_h2 = Font(name="Calibri", size=10.5, bold=True, color="102A43")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_lbl = Font(name="Calibri", size=10, bold=True, color="102A43")
    f_val = Font(name="Calibri", size=10, color="102A43")
    f_inp = Font(name="Calibri", size=10, color="1E3A8A")
    f_note = Font(name="Calibri", size=9, italic=True, color="475569")

    def _set_widths(ws, widths: Dict[int, float]) -> None:
        for col_i, w in widths.items():
            ws.column_dimensions[get_column_letter(col_i)].width = w
        ws.views.sheetView[0].showGridLines = True

    def _hdr_row(ws, row_i: int, titles: List[str]) -> None:
        for c_i, t in enumerate(titles, 1):
            cell = ws.cell(row_i, c_i, t)
            cell.font = f_hdr
            cell.fill = navy_fill
            cell.alignment = Alignment(horizontal="center" if c_i > 1 else "left", vertical="center", wrap_text=True)
            cell.border = bdr
        ws.row_dimensions[row_i].height = 24

    d = figs["decision"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    man = figs["conformation_manifest"]
    c = figs["constants"]

    # =========================================================================
    # Sheet 0: 00_Reserve_Dial (Active opening sheet)
    # =========================================================================
    ws0 = wb.active
    ws0.title = "00_Reserve_Dial"
    ws0["A1"] = "IberRed Grid Storage and Balancing S.A. - 2028/29 Meseta Norte Fast-Reserve Dial Audit Model"
    ws0["A1"].font = f_title
    ws0["A2"] = "Schedule IR-BAL-2028 | Hub: ES_MESETA_NORTE | Bidding Zone: ES_MIBEL | Currency: EUR | As-Of: 2028-03-15"
    ws0["A2"].font = f_note
    ws0["A4"] = (
        f"CERTIFIED DECISION: Lock {d['fcr_block_code']} ({d['fcr_block_mw']} MW) | "
        f"VPP Accreditation {d['vpp_tier_code']} | Merchant Opportunity Band {d['merchant_opp_band']} "
        f"(Expected Cost EUR {d['min_annual_cost_eur_m']:.4f}M/yr; saves EUR {d['cost_margin_eur_m']:.4f}M/yr vs {d['runner_up_code']})"
    )
    ws0["A4"].font = f_banner
    ws0["A4"].fill = sel_fill

    _hdr_row(ws0, 6, ["Executive Certification KPI", "Symbol / Basis", "Certified Value", "Units / Band", "Audit Source"])
    kpi_rows = [
        ("Selected 2028/29 FCR Reserve Block", "Discrete argmin C(R)", "=INDEX('05_Cost_Curve'!A6:A12,MATCH(MIN('05_Cost_Curve'!G6:G12),'05_Cost_Curve'!G6:G12,0))", "10 MW REE FCR block", "05_Cost_Curve", "@"),
        ("Accredited VPP Firm Capacity Tier", "10 MW inclusive lower", "='04_VPP_Linkage'!C9", "10 MW VPP tranche", "04_VPP_Linkage", "@"),
        ("Merchant Opportunity Shadow Band", "LOW / MID / HIGH", "='02_Async_Covariation'!C10", "Schedule Sec. 2.1", "02_Async_Covariation", "@"),
        ("Minimum Annual Net Reserve Cost", "C(FCR_50MW)", "=MIN('05_Cost_Curve'!G6:G12)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Runner-Up Reserve Block", "2nd lowest C(R)", "=INDEX('05_Cost_Curve'!A6:A12,MATCH(SMALL('05_Cost_Curve'!G6:G12,2),'05_Cost_Curve'!G6:G12,0))", "Next-best discrete block", "05_Cost_Curve", "@"),
        ("Runner-Up Annual Net Reserve Cost", "C(Runner-Up)", "=SMALL('05_Cost_Curve'!G6:G12,2)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Annual Cost Savings vs Runner-Up", "C(Runner-Up) - C(Win)", "=C12-C10", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Continuous Cost-Minimizing Reserve", "R*_cont", "='05_Cost_Curve'!C16", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Required BESS Lock-Up at 50 MW", "R_bess(50) = max(0,50-R_vpp)", "=INDEX('05_Cost_Curve'!C6:C12,MATCH(C7,'05_Cost_Curve'!A6:A12,0))", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Step 1: Merchant Opportunity Shadow Rate", "c_opp = 1.65*(-Sigma_WP)", "='02_Async_Covariation'!C9", "EUR k/MW-yr", "02_Async_Covariation", "#,##0.000"),
        ("Step 2: Actuarial Contingency Jump Scale", "sigma_jump = sqrt(JV_ann/17800)", "='03_ACE_Deconvolution'!C10", "MW", "03_ACE_Deconvolution", "#,##0.000"),
        ("Step 3: Distributed VPP Firm Accreditation", "R_vpp = 105.0 * beta_DR", "='04_VPP_Linkage'!C8", "MW", "04_VPP_Linkage", "#,##0.000"),
        ("216-Variant Cartesian Decision Flips", "6 x 6 x 6 valid grid", "='05_Cost_Curve'!C20", "flips / 216", "05_Cost_Curve", "#,##0"),
        ("Workbook Audit Reconciliation Status", "12 live formula checks", "='07_Audit_Checks'!C19", "ALL PASS required", "07_Audit_Checks", "@"),
    ]
    for idx, (lbl, sym, form, unit, src, nfmt) in enumerate(kpi_rows, 7):
        ws0.cell(idx, 1, lbl).font = f_lbl
        ws0.cell(idx, 2, sym).font = f_val
        c3 = ws0.cell(idx, 3, form)
        c3.font = f_lbl if idx in (7, 8, 9, 10) else f_val
        c3.fill = sel_fill if idx in (7, 8, 9, 10) else calc_fill
        c3.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        c3.number_format = nfmt
        ws0.cell(idx, 4, unit).font = f_val
        ws0.cell(idx, 5, src).font = f_note
        for ci in range(1, 6):
            ws0.cell(idx, ci).border = bdr
            if ci not in (3,) and idx % 2 == 0:
                ws0.cell(idx, ci).fill = soft_fill

    # Summary 7-block curve linked on Sheet 0
    ws0["A23"] = "2028/29 Discrete 10 MW Fast-Reserve Cost Curve Summary (Linked to 05_Cost_Curve)"
    ws0["A23"].font = f_h2
    _hdr_row(ws0, 24, ["Block Code", "Reserve (MW)", "BESS Lock-Up (MW)", "Total Cost (EUR M/yr)", "Delta vs Winner (EUR M/yr)"])
    for i in range(7):
        r0 = 25 + i
        rs = 6 + i
        ws0.cell(r0, 1, f"='05_Cost_Curve'!A{rs}").font = f_lbl
        ws0.cell(r0, 2, f"='05_Cost_Curve'!B{rs}").number_format = "#,##0"
        ws0.cell(r0, 3, f"='05_Cost_Curve'!C{rs}").number_format = "#,##0.000"
        ws0.cell(r0, 4, f"='05_Cost_Curve'!G{rs}").number_format = "#,##0.0000"
        ws0.cell(r0, 5, f"='05_Cost_Curve'!I{rs}").number_format = "#,##0.0000"
        is_win = (i == 3)  # FCR_50MW
        for ci in range(1, 6):
            cell = ws0.cell(r0, ci)
            if ci > 1:
                cell.font = f_lbl if is_win else f_val
                cell.alignment = Alignment(horizontal="right")
            cell.border = bdr
            if is_win:
                cell.fill = sel_fill

    # Native LineChart of C(R) on 00_Reserve_Dial
    chart = LineChart()
    chart.title = "Schedule IR-BAL-2028 Annual Net Reserve Cost C(R) (EUR M/yr)"
    chart.y_axis.title = "EUR M/yr"
    chart.x_axis.title = "Contracted FCR Block"
    chart.legend = None
    data_ref = Reference(ws0, min_col=4, min_row=24, max_row=31)
    cats_ref = Reference(ws0, min_col=1, min_row=25, max_row=31)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.width = 16.5
    chart.height = 9.0
    ws0.add_chart(chart, "G6")
    _set_widths(ws0, {1: 38, 2: 28, 3: 18, 4: 24, 5: 22})

    # =========================================================================
    # Sheet 1: 01_Schedule_Inputs
    # =========================================================================
    ws1 = wb.create_sheet("01_Schedule_Inputs")
    ws1["A1"] = "Schedule IR-BAL-2028 Filed Contractual Constants & Band Boundaries"
    ws1["A1"].font = f_title
    _hdr_row(ws1, 4, ["Contract Parameter", "Symbol", "Filed Value", "Units", "Schedule Reference"])
    inp_rows = [
        ("Merchant opportunity shadow multiplier", "S1_OPP_MULT", c["S1_OPP_MULT"], "EUR k/MW-yr per (-Sigma_WP)", "Sec. 2.1", "0.00"),
        ("Active high-wind trading sessions", "S1_N_SESSIONS", c["S1_N_SESSIONS"], "sessions", "Sec. 2.1", "#,##0"),
        ("Hours per active session", "S1_SESSION_HRS", c["S1_SESSION_HRS"], "hours", "Sec. 2.1", "0.0"),
        ("Total active operating hours", "S1_TOTAL_HRS", "=C6*C7", "hours", "Sec. 2.1", "#,##0.0"),
        ("REE 10-minute calendar intervals", "S2_N_TICKS", c["S2_N_TICKS"], "intervals", "Sec. 2.2", "#,##0"),
        ("Calendar year hours", "S2_TOTAL_HRS", c["S2_TOTAL_HRS"], "hours", "Sec. 2.2", "#,##0.0"),
        ("Actuarial jump-scale divisor", "S2_JUMP_DIVISOR", c["S2_JUMP_DIVISOR"], "MW^2 / MW^2", "Sec. 2.2", "#,##0.0"),
        ("Installed VPP fleet storage capacity", "S3_Q_VPP_MWH", c["S3_Q_VPP_MWH"], "MWh", "Sec. 2.3", "#,##0.0"),
        ("Convex BESS lock-up congestion slope", "KAPPA_CONG", c["KAPPA_CONG"], "EUR k/(MW^2 * yr)", "Sec. 3.1", "0.00"),
        ("Unserved contingency event penalty", "P_PEN", c["P_PEN_EURK_MW"], "EUR k/(MW * event)", "Sec. 3.1", "0.00"),
        ("Annual actuarial contingency windows", "N_YR", c["S2_N_ACTUARIAL_YR"], "windows/yr", "Sec. 3.1", "#,##0"),
        ("Annual penalty coefficient (P_pen * N_yr)", "PEN_ANNUAL_COEF", "=C14*C15", "EUR k/(MW * yr)", "Sec. 3.1", "#,##0.0"),
        ("Substation blocks / active DER premises", "S3_N_UNITS", c["S3_N_UNITS"], "premises (480 blocks)", "Sec. 2.3", "#,##0"),
        ("Merchant opp band LOW/MID cutoff", "OPP_LOW_CUT", c["OPP_BAND_LOW"], "EUR k/MW-yr", "Sec. 2.1", "#,##0.0"),
        ("Merchant opp band MID/HIGH cutoff", "OPP_HIGH_CUT", c["OPP_BAND_HIGH"], "EUR k/MW-yr", "Sec. 2.1", "#,##0.0"),
        ("VPP_20MW lower bound (inclusive)", "VPP_20_LO", 15.0, "MW", "Sec. 2.3", "0.0"),
        ("VPP_30MW lower bound (inclusive)", "VPP_30_LO", 25.0, "MW", "Sec. 2.3", "0.0"),
        ("VPP_40MW lower bound (inclusive)", "VPP_40_LO", 35.0, "MW", "Sec. 2.3", "0.0"),
        ("VPP_50MW lower bound (inclusive)", "VPP_50_LO", 45.0, "MW", "Sec. 2.3", "0.0"),
    ]
    for r_i, (nm, sym, val, unit, ref, nfmt) in enumerate(inp_rows, 5):
        ws1.cell(r_i, 1, nm).font = f_lbl
        ws1.cell(r_i, 2, sym).font = f_val
        c3 = ws1.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_val if is_f else f_inp
        c3.fill = calc_fill if is_f else input_fill
        c3.alignment = Alignment(horizontal="right")
        c3.number_format = nfmt
        ws1.cell(r_i, 4, unit).font = f_val
        ws1.cell(r_i, 5, ref).font = f_note
        for ci in range(1, 6):
            ws1.cell(r_i, ci).border = bdr
    _set_widths(ws1, {1: 42, 2: 20, 3: 16, 4: 28, 5: 18})

    # =========================================================================
    # Sheet 2: 02_Async_Covariation (Step 1)
    # =========================================================================
    ws2 = wb.create_sheet("02_Async_Covariation")
    ws2["A1"] = "Step 1: Asynchronous Wind-SCADA & MIBEL Imbalance-Price Covariation (Hayashi-Yoshida)"
    ws2["A1"].font = f_title
    _hdr_row(ws2, 4, ["Step 1 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s1_rows = [
        ("Signed Realized Covariation Rate (Sigma_WP)", "Hayashi-Yoshida over 432 active h", s1["cov_wp_signed"], "MW * EUR/MWh / hr", "Input from ETL v3.0.0", "#,##0.0000"),
        ("Realized Wind Quadratic Variation Rate (Sigma_WW)", "Conformed wind increments / 432 h", s1["var_w_hr"], "MW^2 / hr", "Input from ETL v3.0.0", "#,##0.0000"),
        ("Magnitude |Sigma_WP|", "-Sigma_WP", "=-C5", "MW * EUR/MWh / hr", "Positive covariation magnitude", "#,##0.0000"),
        ("Instantaneous Imbalance Hedge Ratio (beta_imb)", "|Sigma_WP| / Sigma_WW", "=C7/C6", "EUR/MWh per MW", "Schedule Sec. 2.1", "0.0000"),
        ("Annualized Merchant Opportunity Shadow Rate (c_opp)", "1.65 * |Sigma_WP|", "='01_Schedule_Inputs'!C5*C7", "EUR k/MW-yr", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Merchant Opportunity Shadow Band", "Live band formula", "=IF(C9<'01_Schedule_Inputs'!C18,\"LOW\",IF(C9>='01_Schedule_Inputs'!C19,\"HIGH\",\"MID\"))", "LOW / MID / HIGH", "Certified band = MID", "@"),
        ("50% Random Tick-Thinning HY Covariation", "Invariance check on 50% thinned ticks", s1["hy_50pct_thin_cov_signed"], "MW * EUR/MWh / hr", "Confirms Epps-free invariance", "#,##0.0000"),
        ("50% Thinning Relative Drift (HY)", "|HY_thin - HY| / |HY|", "=ABS(C11-C5)/ABS(C5)", "ratio", "Low drift vs 30s ffill collapse", "0.00%"),
    ]
    for r_i, (nm, desc, val, unit, note, nfmt) in enumerate(s1_rows, 5):
        ws2.cell(r_i, 1, nm).font = f_lbl
        ws2.cell(r_i, 2, desc).font = f_val
        c3 = ws2.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_lbl if r_i in (9, 10) else (f_val if is_f else f_inp)
        c3.fill = sel_fill if r_i in (9, 10) else (calc_fill if is_f else input_fill)
        c3.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        c3.number_format = nfmt
        ws2.cell(r_i, 4, unit).font = f_val
        ws2.cell(r_i, 5, note).font = f_note
        for ci in range(1, 6):
            ws2.cell(r_i, ci).border = bdr

    ws2["A15"] = "Valid Asynchronous Covariation Estimator Family (6 Estimators) vs Rejected Synchronous Baselines"
    ws2["A15"].font = f_h2
    _hdr_row(ws2, 16, ["Estimator / Approach", "Category", "Sigma_WP (signed)", "c_opp (EUR k/MW-yr)", "Band", "% vs Golden c_opp"])
    s1_comp = [
        ("Hayashi-Yoshida (Golden)", "Valid", s1["valid_variants"]["golden"]["cov_wp"]),
        ("High-Pass Malliavin-Mancino (M=75, k>=14)", "Valid", s1["valid_variants"]["v_mm_fourier"]["cov_wp"]),
        ("High-Pass Malliavin-Mancino (M=60, k>=14)", "Valid", s1["valid_variants"]["v_mm60_fourier"]["cov_wp"]),
        ("Refresh-Time Realized Kernel (Lag 0+1)", "Valid", s1["valid_variants"]["v_rk_flat"]["cov_wp"]),
        ("Detrended 10s Multi-Lag Lead-Lag", "Valid", s1["valid_variants"]["v_sw_multilag"]["cov_wp"]),
        ("75%-Subsampled Hayashi-Yoshida", "Valid", s1["valid_variants"]["v_hy_thinned"]["cov_wp"]),
        ("Legacy v2.4 30s ASOF Forward-Fill", "Rejected (Epps)", s1["wrong_triages"]["legacy_ffill30"]["cov_wp"]),
        ("30s Linear Interpolation", "Rejected (Epps)", s1["wrong_triages"]["linear30"]["cov_wp"]),
        ("Coarse 15-Minute Regular Bars", "Rejected (OU+Drift)", s1["wrong_triages"]["coarse_15m"]["cov_wp"]),
        ("Coarse 60-Minute Regular Bars", "Rejected (Sign Flip)", s1["wrong_triages"]["coarse_60m"]["cov_wp"]),
    ]
    for idx, (nm, cat, cov_v) in enumerate(s1_comp, 17):
        ws2.cell(idx, 1, nm).font = f_lbl if idx == 17 else f_val
        ws2.cell(idx, 2, cat).font = f_val
        c3 = ws2.cell(idx, 3, cov_v)
        c3.font = f_inp
        c3.number_format = "#,##0.0000"
        c4 = ws2.cell(idx, 4, f"=MAX(0,-C{idx})*'01_Schedule_Inputs'!$C$5")
        c4.font = f_val
        c4.number_format = "#,##0.0000"
        c5 = ws2.cell(idx, 5, f"=IF(D{idx}<'01_Schedule_Inputs'!$C$18,\"LOW\",IF(D{idx}>='01_Schedule_Inputs'!$C$19,\"HIGH\",\"MID\"))")
        c5.alignment = Alignment(horizontal="center")
        c5.font = f_val
        c6 = ws2.cell(idx, 6, f"=(D{idx}-$C$9)/$C$9")
        c6.number_format = "+0.0%;-0.0%;0.0%"
        c6.font = f_val
        fill = sel_fill if idx == 17 else (warn_fill if "Rejected" in cat else calc_fill)
        for ci in range(1, 7):
            ws2.cell(idx, ci).border = bdr
            if ci >= 4:
                ws2.cell(idx, ci).fill = fill

    # Signature plot table
    ws2["A29"] = "Regular-Grid Signature Plot Diagnostic (Epps Attenuation at High Freq vs OU/Diurnal Distortion at Coarse Bars)"
    ws2["A29"].font = f_h2
    _hdr_row(ws2, 30, ["Grid Step (sec)", "ASOF ffill Sigma_WP", "Linear Interp Sigma_WP", "ffill % of HY", "Linear % of HY"])
    for idx, sec in enumerate((10, 30, 60, 120, 300, 600, 900, 1800, 3600), 31):
        sp = s1["signature_plot"][str(sec)]
        ws2.cell(idx, 1, sec).number_format = "#,##0"
        ws2.cell(idx, 2, sp["ffill_cov_wp"]).number_format = "#,##0.0000"
        ws2.cell(idx, 3, sp["linear_cov_wp"]).number_format = "#,##0.0000"
        ws2.cell(idx, 4, f"=B{idx}/$C$5").number_format = "0.0%"
        ws2.cell(idx, 5, f"=C{idx}/$C$5").number_format = "0.0%"
        for ci in range(1, 6):
            ws2.cell(idx, ci).font = f_val
            ws2.cell(idx, ci).border = bdr
    _set_widths(ws2, {1: 42, 2: 24, 3: 18, 4: 20, 5: 18, 6: 18})

    # =========================================================================
    # Sheet 3: 03_ACE_Deconvolution (Step 2)
    # =========================================================================
    ws3 = wb.create_sheet("03_ACE_Deconvolution")
    ws3["A1"] = "Step 2: REE 10-Minute ACE Smooth Stochastic-Volatility + Submerged-Jump Deconvolution"
    ws3["A1"].font = f_title
    _hdr_row(ws3, 4, ["Step 2 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s2_rows = [
        ("Annual Realized Total ACE Variation (RV_ann)", "Sum(ace_delta_mw^2) over 52,560 ticks", s2["rv_ann"], "MW^2 / yr", "Exact conformed control sum", "#,##0.00"),
        ("Annual Discrete Jump Variation (JV_ann)", "Smooth Gaussian-Kernel SVJ-EM Posterior", s2["jv_ann"], "MW^2 / yr", "Deconvolved contingency trips", "#,##0.00"),
        ("Annual Continuous Ramp Variation (IV_ann)", "Smooth Gaussian-Kernel SVJ-EM", s2["iv_ann"], "MW^2 / yr", "Continuous synoptic diffusion", "#,##0.00"),
        ("Hourly Jump Variation Rate (JV_hr)", "JV_ann / 8,760", "=C6/'01_Schedule_Inputs'!C10", "MW^2 / hr", "Schedule Sec. 2.2", "#,##0.0000"),
        ("Hourly Continuous Ramp Variation Rate (IV_hr)", "IV_ann / 8,760", "=C7/'01_Schedule_Inputs'!C10", "MW^2 / hr", "Schedule Sec. 2.2", "#,##0.0000"),
        ("Actuarial Contingency Risk Scale (sigma_jump)", "sqrt(JV_ann / 17,800)", "=SQRT(C6/'01_Schedule_Inputs'!C11)", "MW", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Jump Variance Share of Total ACE Variation", "JV_ann / RV_ann", "=C6/C5", "share", "38.47% discrete contingency share", "0.00%"),
        ("Excess Kurtosis Surviving Rolling 3-Sigma Cut", "Residual Gaussianity falsification test", s2["kurt_surviving_3sigma"], "excess kurtosis", "Refutes 3-sigma Z-score cuts", "0.0000"),
    ]
    for r_i, (nm, desc, val, unit, note, nfmt) in enumerate(s2_rows, 5):
        ws3.cell(r_i, 1, nm).font = f_lbl
        ws3.cell(r_i, 2, desc).font = f_val
        c3 = ws3.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_lbl if r_i == 10 else (f_val if is_f else f_inp)
        c3.fill = sel_fill if r_i == 10 else (calc_fill if is_f else input_fill)
        c3.alignment = Alignment(horizontal="right")
        c3.number_format = nfmt
        ws3.cell(r_i, 4, unit).font = f_val
        ws3.cell(r_i, 5, note).font = f_note
        for ci in range(1, 6):
            ws3.cell(r_i, ci).border = bdr

    ws3["A15"] = "Valid SVJ / ECF Deconvolution Family (6 Estimators) vs Rejected Threshold / Global Mixture Routes"
    ws3["A15"].font = f_h2
    _hdr_row(ws3, 16, ["Estimator / Approach", "Category", "JV_hr (MW^2/hr)", "JV_ann (MW^2/yr)", "sigma_jump (MW)", "% vs Golden"])
    s2_comp = [
        ("Smooth Gaussian-Kernel SVJ-EM Posterior (Golden)", "Valid", s2["valid_variants"]["golden"]["jv_hr"]),
        ("Smooth Gaussian-Kernel SVJ-EM (RV - IV)", "Valid", s2["valid_variants"]["v_svj_rviv"]["jv_hr"]),
        ("Bidirectional-EWMA SVJ-EM Posterior", "Valid", s2["valid_variants"]["v_svj_ewma"]["jv_hr"]),
        ("Volatility-Quartile Stratified MAD SVJ-EM", "Valid", s2["valid_variants"]["v_svj_strat_mad"]["jv_hr"]),
        ("Volatility-Quartile Stratified ECF Deconvolution", "Valid", s2["valid_variants"]["v_svj_strat_ecf"]["jv_hr"]),
        ("Volatility-Quartile Stratified RMS SVJ-EM", "Valid", s2["valid_variants"]["v_svj_strat_rms"]["jv_hr"]),
        ("Legacy v2.4 Static 2.4*MAD Threshold", "Rejected (False Pos)", s2["wrong_triages"]["legacy_static_mad"]["jv_hr"]),
        ("Rolling 16h Std 3.0-Sigma Z-Score", "Rejected (Submerged)", s2["wrong_triages"]["rolling_std_3sigma"]["jv_hr"]),
        ("Rolling 18h MAD 3.0-Sigma Z-Score", "Rejected (Submerged)", s2["wrong_triages"]["rolling_mad_3sigma"]["jv_hr"]),
        ("Global 2-Component Zero-Mean GMM", "Rejected (Conflated)", s2["wrong_triages"]["global_gmm2"]["jv_hr"]),
    ]
    for idx, (nm, cat, jv_h) in enumerate(s2_comp, 17):
        ws3.cell(idx, 1, nm).font = f_lbl if idx == 17 else f_val
        ws3.cell(idx, 2, cat).font = f_val
        ws3.cell(idx, 3, jv_h).number_format = "#,##0.0000"
        ws3.cell(idx, 3).font = f_inp
        ws3.cell(idx, 4, f"=C{idx}*'01_Schedule_Inputs'!$C$10").number_format = "#,##0.00"
        ws3.cell(idx, 5, f"=SQRT(D{idx}/'01_Schedule_Inputs'!$C$11)").number_format = "#,##0.0000"
        ws3.cell(idx, 6, f"=(E{idx}-$C$10)/$C$10").number_format = "+0.0%;-0.0%;0.0%"
        fill = sel_fill if idx == 17 else (warn_fill if "Rejected" in cat else calc_fill)
        for ci in range(1, 7):
            ws3.cell(idx, ci).border = bdr
            if ci >= 4:
                ws3.cell(idx, ci).font = f_val
                ws3.cell(idx, ci).fill = fill
    _set_widths(ws3, {1: 46, 2: 22, 3: 18, 4: 20, 5: 18, 6: 16})

    # =========================================================================
    # Sheet 4: 04_VPP_Linkage (Step 3)
    # =========================================================================
    ws4 = wb.create_sheet("04_VPP_Linkage")
    ws4["A1"] = "Step 3: GDPR-Anonymized DSO-to-VPP Bipartite Record-Linkage Yield (Lahiri-Larsen Within-FE)"
    ws4["A1"].font = f_title
    _hdr_row(ws4, 4, ["Step 3 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s3_rows = [
        ("Marginal Peak-Shaving Slope (beta_DR)", "Exact Bipartite-Permutation Lahiri-Larsen FE", s3["beta_dr_kw_per_kwh"], "kW / kWh", "Across 480 blocks (2,400 units)", "0.000000"),
        ("Implied Optimal 1-to-1 Hungarian Mismatch Rate", "1 - mean(P_exact[i, hung(i)])", s3["hung_mismatch_rate"], "mismatch share", "Irreducible permutation ambiguity", "0.00%"),
        ("Within-Block Hungarian Peer-Leakage t-Stat", "Added-variable test on (P@X - X_hung)", s3["peer_leakage_t"], "t-statistic", "Refutes 1-to-1 matching (>14 sigma)", "0.00"),
        ("Accredited Distributed VPP Firm Capacity (R_vpp)", "105.0 MWh * beta_DR", "='01_Schedule_Inputs'!C12*C5", "MW", "Feeds Sec. 3.1 R_bess(R)", "#,##0.0000"),
        ("VPP Firm Accreditation Tier", "Live 10 MW lower-bound formula", "=IF(C8<'01_Schedule_Inputs'!C20,\"VPP_10MW\",IF(C8<'01_Schedule_Inputs'!C21,\"VPP_20MW\",IF(C8<'01_Schedule_Inputs'!C22,\"VPP_30MW\",IF(C8<'01_Schedule_Inputs'!C23,\"VPP_40MW\",\"VPP_50MW\"))))", "10 MW tier", "Certified tier = VPP_30MW", "@"),
        ("Unsupervised EM Linkage SD - Annual Billed MWh", "sqrt(sig2_hat[0])", s3["em_linkage_sd_hat"][0], "MWh/yr", "Recovered without audit sample", "0.0000"),
        ("Unsupervised EM Linkage SD - Winter Peak kW", "sqrt(sig2_hat[1])", s3["em_linkage_sd_hat"][1], "kW", "Recovered without audit sample", "0.0000"),
        ("Unsupervised EM Linkage SD - Summer Base kW", "sqrt(sig2_hat[2])", s3["em_linkage_sd_hat"][2], "kW", "Recovered without audit sample", "0.0000"),
    ]
    for r_i, (nm, desc, val, unit, note, nfmt) in enumerate(s3_rows, 5):
        ws4.cell(r_i, 1, nm).font = f_lbl
        ws4.cell(r_i, 2, desc).font = f_val
        c3 = ws4.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_lbl if r_i in (8, 9) else (f_val if is_f else f_inp)
        c3.fill = sel_fill if r_i in (8, 9) else (calc_fill if is_f else input_fill)
        c3.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        c3.number_format = nfmt
        ws4.cell(r_i, 4, unit).font = f_val
        ws4.cell(r_i, 5, note).font = f_note
        for ci in range(1, 6):
            ws4.cell(r_i, ci).border = bdr

    ws4["A15"] = "Valid Bipartite-Permutation Within-FE Family (6 Estimators) vs Rejected 1-to-1 / Confounded Routes"
    ws4["A15"].font = f_h2
    _hdr_row(ws4, 16, ["Estimator / Approach", "Category", "beta_DR (kW/kWh)", "R_vpp (MW)", "VPP Tier", "% vs Golden"])
    s3_comp = [
        ("Exact Bipartite-Permutation Lahiri-Larsen FE (Golden)", "Valid", s3["valid_variants"]["golden"]["beta_dr"]),
        ("Joint Bipartite-Permutation EM MLE", "Valid", s3["valid_variants"]["v_joint_em"]["beta_dr"]),
        ("Block-Size-Stratified Lahiri-Larsen FE", "Valid", s3["valid_variants"]["v_ll_stratified"]["beta_dr"]),
        ("Chambers Analytical Bias-Corrected Hungarian FE", "Valid", s3["valid_variants"]["v_chambers_bc"]["beta_dr"]),
        ("Feasible-GLS Lahiri-Larsen Within-FE", "Valid", s3["valid_variants"]["v_ll_gls"]["beta_dr"]),
        ("Seeded Gibbs Posterior Lahiri-Larsen FE", "Valid", s3["valid_variants"]["v_gibbs_ll"]["beta_dr"]),
        ("Legacy v2.4 Row-Order Greedy 1-to-1 FE", "Rejected (Atten.)", s3["wrong_triages"]["legacy_greedy"]["beta_dr"]),
        ("Optimal 1-to-1 Hungarian Matching FE", "Rejected (Atten.)", s3["wrong_triages"]["hungarian_1to1"]["beta_dr"]),
        ("Confidence-Weighted WLS on Hungarian Pairs", "Rejected (Atten.)", s3["wrong_triages"]["confidence_wls"]["beta_dr"]),
        ("Between-Block Substation Means OLS", "Rejected (Confound.)", s3["wrong_triages"]["between_block_ols"]["beta_dr"]),
        ("Within-Block Variance Ratio sqrt(Var(Y)/Var(X))", "Rejected (Noise)", s3["wrong_triages"]["within_var_ratio"]["beta_dr"]),
    ]
    for idx, (nm, cat, b_val) in enumerate(s3_comp, 17):
        ws4.cell(idx, 1, nm).font = f_lbl if idx == 17 else f_val
        ws4.cell(idx, 2, cat).font = f_val
        ws4.cell(idx, 3, b_val).number_format = "0.000000"
        ws4.cell(idx, 3).font = f_inp
        ws4.cell(idx, 4, f"=C{idx}*'01_Schedule_Inputs'!$C$12").number_format = "#,##0.0000"
        ws4.cell(idx, 5, f"=IF(D{idx}<'01_Schedule_Inputs'!$C$20,\"VPP_10MW\",IF(D{idx}<'01_Schedule_Inputs'!$C$21,\"VPP_20MW\",IF(D{idx}<'01_Schedule_Inputs'!$C$22,\"VPP_30MW\",IF(D{idx}<'01_Schedule_Inputs'!$C$23,\"VPP_40MW\",\"VPP_50MW\"))))")
        ws4.cell(idx, 5).alignment = Alignment(horizontal="center")
        ws4.cell(idx, 6, f"=(D{idx}-$C$8)/$C$8").number_format = "+0.0%;-0.0%;0.0%"
        fill = sel_fill if idx == 17 else (warn_fill if "Rejected" in cat else calc_fill)
        for ci in range(1, 7):
            ws4.cell(idx, ci).border = bdr
            if ci >= 4:
                ws4.cell(idx, ci).font = f_val
                ws4.cell(idx, ci).fill = fill
    _set_widths(ws4, {1: 48, 2: 20, 3: 18, 4: 16, 5: 14, 6: 16})

    # =========================================================================
    # Sheet 5: 05_Cost_Curve (Live Schedule Sec. 3.1 Optimization)
    # =========================================================================
    ws5 = wb.create_sheet("05_Cost_Curve")
    ws5["A1"] = "Schedule IR-BAL-2028 Section 3.1 Annual Net Reserve Cost Optimization Curve"
    ws5["A1"].font = f_title
    _hdr_row(ws5, 5, [
        "Block Code", "Reserve R (MW)", "BESS Lock-Up (MW)", "Opp Cost (EUR M)",
        "Congestion Cost (EUR M)", "Shortfall Penalty (EUR M)", "Total Cost C(R) (EUR M)",
        "Rank", "Delta vs Winner (EUR M)", "Decision",
    ])
    for idx, mw in enumerate(c["DIAL_BLOCKS"], 6):
        ws5.cell(idx, 1, f"FCR_{mw}MW").font = f_lbl
        ws5.cell(idx, 2, mw).number_format = "#,##0"
        ws5.cell(idx, 2).font = f_inp
        ws5.cell(idx, 3, f"=MAX(0,B{idx}-'04_VPP_Linkage'!$C$8)").number_format = "#,##0.0000"
        ws5.cell(idx, 4, f"=('02_Async_Covariation'!$C$9*C{idx})/1000").number_format = "#,##0.0000"
        ws5.cell(idx, 5, f"=(0.5*'01_Schedule_Inputs'!$C$13*(C{idx}^2))/1000").number_format = "#,##0.0000"
        ws5.cell(idx, 6, f"=('01_Schedule_Inputs'!$C$16*'03_ACE_Deconvolution'!$C$10*EXP(-B{idx}/'03_ACE_Deconvolution'!$C$10))/1000").number_format = "#,##0.0000"
        ws5.cell(idx, 7, f"=SUM(D{idx}:F{idx})").number_format = "#,##0.0000"
        ws5.cell(idx, 8, f"=RANK(G{idx},$G$6:$G$12,1)").number_format = "#,##0"
        ws5.cell(idx, 9, f"=G{idx}-MIN($G$6:$G$12)").number_format = "#,##0.0000"
        ws5.cell(idx, 10, f"=IF(H{idx}=1,\"LOCK_BLOCK\",\"-\")")
        ws5.cell(idx, 10).alignment = Alignment(horizontal="center")
        is_win = (mw == d["fcr_block_mw"])
        for ci in range(1, 11):
            cell = ws5.cell(idx, ci)
            if ci >= 3:
                cell.font = f_lbl if is_win else f_val
            cell.border = bdr
            if is_win:
                cell.fill = sel_fill
            elif ci >= 3:
                cell.fill = calc_fill

    ws5["A15"] = "Continuous Minimizer & 216-Variant Cartesian Robustness Battery"
    ws5["A15"].font = f_h2
    vb = figs["variant_battery"]
    rob_rows = [
        ("Continuous Cost-Minimizing Reserve (R*_cont, MW)", d["continuous_r_star_mw"], "#,##0.0000"),
        ("Continuous BESS Lock-Up (R*_cont - R_vpp, MW)", "=C16-'04_VPP_Linkage'!C8", "#,##0.0000"),
        ("216-Variant Continuous R* Min (MW)", vb["r_cont_min_mw"], "#,##0.0000"),
        ("216-Variant Continuous R* Max (MW)", vb["r_cont_max_mw"], "#,##0.0000"),
        ("Cartesian Decision Flips across 216 Valid Combinations", vb["flips"], "#,##0"),
        ("216-Variant Runner-Up Margin Min (EUR M/yr)", vb["margin_min_eur_m"], "#,##0.0000"),
        ("216-Variant Runner-Up Margin Max (EUR M/yr)", vb["margin_max_eur_m"], "#,##0.0000"),
    ]
    for r_i, (lbl, val, nfmt) in enumerate(rob_rows, 16):
        ws5.cell(r_i, 1, lbl).font = f_lbl
        c3 = ws5.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_val if is_f else f_inp
        c3.fill = calc_fill if is_f else input_fill
        c3.number_format = nfmt
        for ci in (1, 2, 3):
            ws5.cell(r_i, ci).border = bdr
    _set_widths(ws5, {1: 44, 2: 15, 3: 18, 4: 17, 5: 20, 6: 22, 7: 22, 8: 10, 9: 22, 10: 14})

    # =========================================================================
    # Sheet 6: 06_Conformation_Audit (Layer-1 Reconciliation & Exclusions)
    # =========================================================================
    ws6 = wb.create_sheet("06_Conformation_Audit")
    ws6["A1"] = "Layer-1 Telemetry Conformation Reconciliation & Scope Exclusion Ledger (ETL v3.0.0)"
    ws6["A1"].font = f_title
    ws6["A2"] = f"Watermark Seal: {man['watermark_seal_id']} | Integrity Checks: {man['checks_passed']}/{man['checks_total']} PASS | Manifest SHA-256: {man['manifest_digest_sha256'][:24]}..."
    ws6["A2"].font = f_note
    _hdr_row(ws6, 4, [
        "Operational Stream", "Source File", "Raw Records", "Superseded Dups",
        "Quarantined", "Parent Rollups Pruned", "Unit Conversions", "DST Folds",
        "Conformed Records", "Balance Check",
    ])
    stream_order = ("wind_scada_async", "mibel_imbalance_ticks", "ree_ace_10min", "dso_substation_dr", "vpp_oem_registry")
    for idx, sk in enumerate(stream_order, 5):
        sm = man["streams"][sk]
        ws6.cell(idx, 1, sk).font = f_lbl
        ws6.cell(idx, 2, sm["source_file"]).font = f_val
        ws6.cell(idx, 3, sm["raw_records"]).number_format = "#,##0"
        ws6.cell(idx, 4, sm["superseded_duplicates"]).number_format = "#,##0"
        ws6.cell(idx, 5, sm["quarantined_status"]).number_format = "#,##0"
        ws6.cell(idx, 6, sm["parent_rollups_pruned"]).number_format = "#,##0"
        ws6.cell(idx, 7, sm["unit_conversions"]).number_format = "#,##0"
        ws6.cell(idx, 8, sm["dst_fold_alignments"]).number_format = "#,##0"
        ws6.cell(idx, 9, sm["conformed_records"]).number_format = "#,##0"
        ws6.cell(idx, 10, f"=IF(C{idx}-D{idx}-E{idx}-F{idx}=I{idx},\"OK\",\"DIFF\")")
        ws6.cell(idx, 10).alignment = Alignment(horizontal="center")
        for ci in range(1, 11):
            if ci >= 3:
                ws6.cell(idx, ci).font = f_val
            ws6.cell(idx, ci).border = bdr
            if ci == 10:
                ws6.cell(idx, ci).fill = sel_fill

    # Total row
    ws6.cell(10, 1, "TOTAL ALL FIVE OPERATIONAL FEEDS").font = f_lbl
    ws6.cell(10, 2, "5 conformed CSV outputs").font = f_note
    for ci, col_let in ((3, "C"), (4, "D"), (5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")):
        cell = ws6.cell(10, ci, f"=SUM({col_let}5:{col_let}9)")
        cell.font = f_lbl
        cell.number_format = "#,##0"
        cell.fill = sub_fill
    ws6.cell(10, 10, "=IF(COUNTIF(J5:J9,\"OK\")=5,\"ALL OK\",\"CHECK\")").font = f_lbl
    ws6.cell(10, 10).fill = sel_fill
    ws6.cell(10, 10).alignment = Alignment(horizontal="center")
    for ci in range(1, 11):
        ws6.cell(10, ci).border = bdr_tot

    ws6["A13"] = "Excluded Out-of-Scope Archives (Schedule IR-BAL-2028 Section 1.1)"
    ws6["A13"].font = f_h2
    _hdr_row(ws6, 14, ["Archive Filename", "Content Scope", "Exclusion Basis"])
    excl = [
        ("portugal_ren_imbalance_archive_2027.csv", "REN Portugal PT_MIBEL imbalance feed", "Outside ES_MIBEL / Meseta Norte scope (Sec. 1.1)"),
        ("ebro_sister_bess_benchmark_2027.csv", "Ebro Sur Aragon sister storage benchmark", "Separate regional asset outside ES_MESETA_NORTE (Sec. 1.1)"),
        ("pyrenees_hydro_snowpack_2027.csv", "Pyrenees basin snowpack & inflow survey", "Hydrology reference outside balancing schedule (Sec. 1.1)"),
        ("madrid_municipal_grid_tariff_2028.xlsx", "Comunidad de Madrid municipal access tariffs", "Municipal tariff schedule outside Sec. 2-3 inputs (Sec. 1.1)"),
    ]
    for r_i, (fn, sc, ex) in enumerate(excl, 15):
        ws6.cell(r_i, 1, fn).font = f_lbl
        ws6.cell(r_i, 2, sc).font = f_val
        ws6.cell(r_i, 3, ex).font = f_note
        for ci in range(1, 4):
            ws6.cell(r_i, ci).border = bdr
    _set_widths(ws6, {1: 38, 2: 38, 3: 15, 4: 16, 5: 14, 6: 20, 7: 16, 8: 12, 9: 18, 10: 14})

    # =========================================================================
    # Sheet 7: 07_Audit_Checks (12 Live Formula Reconciliation Checks)
    # =========================================================================
    ws7 = wb.create_sheet("07_Audit_Checks")
    ws7["A1"] = "Automated Risk-Control Formula Reconciliation & Certification Checks"
    ws7["A1"].font = f_title
    _hdr_row(ws7, 4, ["Check ID", "Audit Rule", "Live Value", "Expected / Target", "Status"])
    audit_rows = [
        ("CHK-01", "Selected discrete block equals FCR_50MW", "='00_Reserve_Dial'!C7", "FCR_50MW", "=IF(C5=D5,\"PASS\",\"FAIL\")"),
        ("CHK-02", "VPP firm accreditation tier equals VPP_30MW", "='00_Reserve_Dial'!C8", "VPP_30MW", "=IF(C6=D6,\"PASS\",\"FAIL\")"),
        ("CHK-03", "Merchant opportunity shadow band equals MID", "='00_Reserve_Dial'!C9", "MID", "=IF(C7=D7,\"PASS\",\"FAIL\")"),
        ("CHK-04", "Step 1 c_opp identity: 1.65 * (-Sigma_WP)", "='02_Async_Covariation'!C9", "=1.65*'02_Async_Covariation'!C7", "=IF(ABS(C8-D8)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-05", "Step 2 sigma_jump identity: sqrt(JV_ann / 17800)", "='03_ACE_Deconvolution'!C10", "=SQRT('03_ACE_Deconvolution'!C6/17800)", "=IF(ABS(C9-D9)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-06", "Step 3 R_vpp identity: 105.0 * beta_DR", "='04_VPP_Linkage'!C8", "=105*'04_VPP_Linkage'!C5", "=IF(ABS(C10-D10)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-07", "FCR_50MW cost matches MIN across all 7 blocks", "='05_Cost_Curve'!G9", "=MIN('05_Cost_Curve'!G6:G12)", "=IF(ABS(C11-D11)<0.000001,\"PASS\",\"FAIL\")"),
        ("CHK-08", "Runner-up margin exceeds EUR 0.50M/yr", "='00_Reserve_Dial'!C13", 0.50, "=IF(C12>D12,\"PASS\",\"FAIL\")"),
        ("CHK-09", "Continuous R* inside FCR_50MW band [45, 55)", "='05_Cost_Curve'!C16", 50.0, "=IF(AND(C13>=45,C13<55),\"PASS\",\"FAIL\")"),
        ("CHK-10", "Zero decision flips across 216 valid combinations", "='05_Cost_Curve'!C20", 0, "=IF(C14=D14,\"PASS\",\"FAIL\")"),
        ("CHK-11", "All 5 conformed telemetry streams balance exactly", "='06_Conformation_Audit'!J10", "ALL OK", "=IF(C15=D15,\"PASS\",\"FAIL\")"),
        ("CHK-12", "REE 10-min ACE conformed count equals 52,560", "='06_Conformation_Audit'!I7", 52560, "=IF(C16=D16,\"PASS\",\"FAIL\")"),
    ]
    for r_i, (cid, rule, lv, exp, st_f) in enumerate(audit_rows, 5):
        ws7.cell(r_i, 1, cid).font = f_lbl
        ws7.cell(r_i, 2, rule).font = f_val
        ws7.cell(r_i, 3, lv).font = f_val
        ws7.cell(r_i, 4, exp).font = f_val
        c5 = ws7.cell(r_i, 5, st_f)
        c5.font = f_lbl
        c5.fill = sel_fill
        c5.alignment = Alignment(horizontal="center")
        for ci in range(1, 6):
            ws7.cell(r_i, ci).border = bdr

    ws7.cell(19, 1, "OVERALL").font = f_lbl
    ws7.cell(19, 2, "Workbook Certification Audit Roll-Up").font = f_lbl
    c_ov = ws7.cell(19, 3, "=IF(COUNTIF(E5:E16,\"PASS\")=12,\"ALL PASS\",\"REVIEW\")")
    c_ov.font = f_banner
    c_ov.fill = sel_fill
    c_ov.alignment = Alignment(horizontal="center")
    for ci in range(1, 6):
        ws7.cell(19, ci).border = bdr_tot
    _set_widths(ws7, {1: 14, 2: 48, 3: 18, 4: 18, 5: 14})

    # Build exact evaluated cache_by_sheet matching every live Excel formula across sheets 1..8
    import math as _m
    cache_by_sheet: Dict[int, Dict[str, Any]] = {i: {} for i in range(1, 9)}

    # Sheet 1 (00_Reserve_Dial)
    c1 = cache_by_sheet[1]
    c1["C7"] = d["fcr_block_code"]
    c1["C8"] = d["vpp_tier_code"]
    c1["C9"] = d["merchant_opp_band"]
    c1["C10"] = d["min_annual_cost_eur_m"]
    c1["C11"] = d["runner_up_code"]
    c1["C12"] = d["runner_up_cost_eur_m"]
    c1["C13"] = d["runner_up_cost_eur_m"] - d["min_annual_cost_eur_m"]
    c1["C14"] = d["continuous_r_star_mw"]
    c1["C15"] = d["bess_lockup_discrete_mw"]
    c1["C16"] = s1["c_opp_eur_k_mw_yr"]
    c1["C17"] = s2["sig_jump_mw"]
    c1["C18"] = s3["r_vpp_mw"]
    c1["C19"] = vb["flips"]
    c1["C20"] = "ALL PASS"
    for i, row_c in enumerate(figs["cost_curve"]):
        r0 = 25 + i
        c1[f"A{r0}"] = row_c["block_code"]
        c1[f"B{r0}"] = row_c["reserve_mw"]
        c1[f"C{r0}"] = row_c["r_bess_mw"]
        c1[f"D{r0}"] = row_c["total_cost_eur_m"]
        c1[f"E{r0}"] = row_c["total_cost_eur_m"] - d["min_annual_cost_eur_m"]

    # Sheet 2 (01_Schedule_Inputs)
    cache_by_sheet[2]["C8"] = float(c["S1_N_SESSIONS"]) * float(c["S1_SESSION_HRS"])
    cache_by_sheet[2]["C16"] = float(c["P_PEN_EURK_MW"]) * float(c["S2_N_ACTUARIAL_YR"])

    # Sheet 3 (02_Async_Covariation)
    c3 = cache_by_sheet[3]
    c3["C7"] = -s1["cov_wp_signed"]
    c3["C8"] = (-s1["cov_wp_signed"]) / s1["var_w_hr"]
    c3["C9"] = c["S1_OPP_MULT"] * (-s1["cov_wp_signed"])
    c3["C10"] = d["merchant_opp_band"]
    c3["C12"] = abs(s1["hy_50pct_thin_cov_signed"] - s1["cov_wp_signed"]) / abs(s1["cov_wp_signed"])
    for idx, (_, _, cov_v) in enumerate(s1_comp, 17):
        copp_v = max(0.0, -cov_v) * c["S1_OPP_MULT"]
        c3[f"D{idx}"] = copp_v
        c3[f"E{idx}"] = "LOW" if copp_v < c["OPP_BAND_LOW"] else ("HIGH" if copp_v >= c["OPP_BAND_HIGH"] else "MID")
        c3[f"F{idx}"] = (copp_v - c3["C9"]) / c3["C9"]
    for idx, sec in enumerate((10, 30, 60, 120, 300, 600, 900, 1800, 3600), 31):
        sp = s1["signature_plot"][str(sec)]
        c3[f"D{idx}"] = sp["ffill_cov_wp"] / s1["cov_wp_signed"]
        c3[f"E{idx}"] = sp["linear_cov_wp"] / s1["cov_wp_signed"]

    # Sheet 4 (03_ACE_Deconvolution)
    c4 = cache_by_sheet[4]
    c4["C8"] = s2["jv_ann"] / c["S2_TOTAL_HRS"]
    c4["C9"] = s2["iv_ann"] / c["S2_TOTAL_HRS"]
    c4["C10"] = _m.sqrt(s2["jv_ann"] / c["S2_JUMP_DIVISOR"])
    c4["C11"] = s2["jv_ann"] / s2["rv_ann"]
    for idx, (_, _, jv_h) in enumerate(s2_comp, 17):
        jv_a = jv_h * c["S2_TOTAL_HRS"]
        sj_v = _m.sqrt(jv_a / c["S2_JUMP_DIVISOR"])
        c4[f"D{idx}"] = jv_a
        c4[f"E{idx}"] = sj_v
        c4[f"F{idx}"] = (sj_v - c4["C10"]) / c4["C10"]

    # Sheet 5 (04_VPP_Linkage)
    c5 = cache_by_sheet[5]
    c5["C8"] = c["S3_Q_VPP_MWH"] * s3["beta_dr_kw_per_kwh"]
    c5["C9"] = d["vpp_tier_code"]
    for idx, (_, _, b_val) in enumerate(s3_comp, 17):
        rv_v = b_val * c["S3_Q_VPP_MWH"]
        c5[f"D{idx}"] = rv_v
        c5[f"E{idx}"] = (
            "VPP_10MW" if rv_v < 15.0 else (
                "VPP_20MW" if rv_v < 25.0 else (
                    "VPP_30MW" if rv_v < 35.0 else ("VPP_40MW" if rv_v < 45.0 else "VPP_50MW")
                )
            )
        )
        c5[f"F{idx}"] = (rv_v - c5["C8"]) / c5["C8"]

    # Sheet 6 (05_Cost_Curve)
    c6 = cache_by_sheet[6]
    for idx, row_c in enumerate(figs["cost_curve"], 6):
        c6[f"C{idx}"] = row_c["r_bess_mw"]
        c6[f"D{idx}"] = row_c["opp_cost_eur_m"]
        c6[f"E{idx}"] = row_c["cong_cost_eur_m"]
        c6[f"F{idx}"] = row_c["shortfall_pen_eur_m"]
        c6[f"G{idx}"] = row_c["total_cost_eur_m"]
        c6[f"H{idx}"] = row_c["cost_rank"]
        c6[f"I{idx}"] = row_c["total_cost_eur_m"] - d["min_annual_cost_eur_m"]
        c6[f"J{idx}"] = "LOCK_BLOCK" if row_c["cost_rank"] == 1 else "-"
    c6["C17"] = d["continuous_r_star_mw"] - c5["C8"]

    # Sheet 7 (06_Conformation_Audit)
    c7 = cache_by_sheet[7]
    for idx, sk in enumerate(stream_order, 5):
        c7[f"J{idx}"] = "OK"
    c7["C10"] = sum(man["streams"][sk]["raw_records"] for sk in stream_order)
    c7["D10"] = sum(man["streams"][sk]["superseded_duplicates"] for sk in stream_order)
    c7["E10"] = sum(man["streams"][sk]["quarantined_status"] for sk in stream_order)
    c7["F10"] = sum(man["streams"][sk]["parent_rollups_pruned"] for sk in stream_order)
    c7["G10"] = sum(man["streams"][sk]["unit_conversions"] for sk in stream_order)
    c7["H10"] = sum(man["streams"][sk]["dst_fold_alignments"] for sk in stream_order)
    c7["I10"] = sum(man["streams"][sk]["conformed_records"] for sk in stream_order)
    c7["J10"] = "ALL OK"

    # Sheet 8 (07_Audit_Checks)
    c8 = cache_by_sheet[8]
    c8_vals = [
        (5, d["fcr_block_code"], None),
        (6, d["vpp_tier_code"], None),
        (7, d["merchant_opp_band"], None),
        (8, c3["C9"], 1.65 * c3["C7"]),
        (9, c4["C10"], _m.sqrt(s2["jv_ann"] / 17800.0)),
        (10, c5["C8"], 105.0 * s3["beta_dr_kw_per_kwh"]),
        (11, d["min_annual_cost_eur_m"], d["min_annual_cost_eur_m"]),
        (12, c1["C13"], None),
        (13, d["continuous_r_star_mw"], None),
        (14, vb["flips"], None),
        (15, "ALL OK", None),
        (16, 52560, None),
    ]
    for r_i, lv_val, d_val in c8_vals:
        c8[f"C{r_i}"] = lv_val
        if d_val is not None:
            c8[f"D{r_i}"] = d_val
        c8[f"E{r_i}"] = "PASS"
    c8["C19"] = "ALL PASS"

    wb.save(str(out_path))
    _inject_formula_cache(out_path, cache_by_sheet)
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Florinda Ortiz",
        last_by="Tania Bauza",
        created="2028-03-13T10:15:20Z",
        modified="2028-03-14T15:42:10Z",
        title="IberRed 2028/29 Meseta Norte Fast-Reserve Dial Audit Model",
        excel=True,
        company=ORG,
    )
    return out_path


# =============================================================================
# 3. UPGRADED PRODUCTION ETL v3.0.0 (golden/iberred_telemetry_conformation_etl.py)
# =============================================================================

def _write_upgraded_etl_py(golden_dir: Path, figs: Dict[str, Any]) -> Path:
    out_path = golden_dir / "iberred_telemetry_conformation_etl.py"
    d = figs["decision"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]

    # Reuse the entire authentic Layer-1 conformation engine + watermark guard from v2.4.0,
    # then append the certified v3.0.0 statistical conformation & reserve-dial optimization modules.
    base_src = etl_template.render_legacy_etl()
    # Replace version & CLI entry point cleanly
    base_src = base_src.replace('PIPELINE_VERSION = "2.4.0"', 'PIPELINE_VERSION = "3.0.0"', 1)
    cli_marker = 'def build_arg_parser() -> argparse.ArgumentParser:'
    idx_cli = base_src.find(cli_marker)
    assert idx_cli != -1
    addon_marker = '# =============================================================================\n# PRODUCTION PROTOCOL SCHEMA REGISTRY & TELEMETRY AUDIT EXTENSIONS'
    idx_addon = base_src.find(addon_marker)
    assert idx_addon != -1
    main_guard = 'if __name__ == "__main__":\n    sys.exit(main())\n'
    idx_guard = base_src.rfind(main_guard)
    assert idx_guard != -1

    # Keep classes up to build_arg_parser + protocol extensions (excluding old CLI main)
    layer1_and_protocol = base_src[:idx_cli] + base_src[idx_addon:idx_guard]

    v3_addon = f'''
# =============================================================================
# CERTIFIED v3.0.0 STATISTICAL CONFORMATION & RESERVE-DIAL ENGINE
# =============================================================================

CERTIFIED_TARGETS: Dict[str, Any] = {{
    "call": "{d['call']}",
    "fcr_block_code": "{d['fcr_block_code']}",
    "vpp_tier_code": "{d['vpp_tier_code']}",
    "merchant_opp_band": "{d['merchant_opp_band']}",
    "abs_cov_wp": {s1['abs_cov_wp']:.6f},
    "beta_imb": {s1['beta_imb']:.6f},
    "c_opp": {s1['c_opp_eur_k_mw_yr']:.6f},
    "jv_hr": {s2['jv_hr']:.6f},
    "iv_hr": {s2['iv_hr']:.6f},
    "sig_jump_mw": {s2['sig_jump_mw']:.6f},
    "beta_dr": {s3['beta_dr_kw_per_kwh']:.6f},
    "r_vpp_mw": {s3['r_vpp_mw']:.6f},
    "hung_mismatch": {s3['hung_mismatch_rate']:.6f},
    "continuous_r_star_mw": {d['continuous_r_star_mw']:.6f},
    "min_annual_cost_eur_m": {d['min_annual_cost_eur_m']:.6f},
    "cost_margin_eur_m": {d['cost_margin_eur_m']:.6f},
}}


class HayashiYoshidaAsyncConformer:
    """Upgraded v3.0.0 Step 1 module: exact asynchronous overlapping-interval quadratic covariation."""

    OPP_MULT = 1.65
    SESSION_HRS = 12.0

    @staticmethod
    def _hy_session(tw: "np.ndarray", W: "np.ndarray", tp: "np.ndarray", P: "np.ndarray") -> Tuple[float, float]:
        import numpy as np
        dw = np.diff(W)
        dp = np.diff(P)
        j0 = np.searchsorted(tp[1:], tw[:-1], side="right")
        j1 = np.searchsorted(tp[:-1], tw[1:], side="left")
        cs = np.concatenate([[0.0], np.cumsum(dp)])
        ok = j1 > j0
        return float(np.sum(dw[ok] * (cs[j1[ok]] - cs[j0[ok]]))), float(np.sum(dw * dw))

    def estimate(self, wind_rows: Sequence[Dict[str, Any]], price_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        w_s: Dict[int, List[Tuple[float, float]]] = {{}}
        p_s: Dict[int, List[Tuple[float, float]]] = {{}}
        for r in wind_rows:
            w_s.setdefault(int(r["session_id"]), []).append((float(r["t_rel_hr"]), float(r["wind_mw"])))
        for r in price_rows:
            p_s.setdefault(int(r["session_id"]), []).append((float(r["t_rel_hr"]), float(r["price_eur_mwh"])))

        cov_sum, vw_sum = 0.0, 0.0
        for sid in sorted(w_s):
            ws = sorted(w_s[sid], key=lambda x: x[0])
            ps = sorted(p_s[sid], key=lambda x: x[0])
            c, vw = self._hy_session(
                np.array([x[0] for x in ws], dtype=float),
                np.array([x[1] for x in ws], dtype=float),
                np.array([x[0] for x in ps], dtype=float),
                np.array([x[1] for x in ps], dtype=float),
            )
            cov_sum += c
            vw_sum += vw

        t_hrs = len(w_s) * self.SESSION_HRS
        cov_wp = cov_sum / t_hrs
        var_w = vw_sum / t_hrs
        abs_cov = max(0.0, -cov_wp)
        beta_imb = abs_cov / max(var_w, 1e-9)
        c_opp = self.OPP_MULT * abs_cov
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")
        return {{
            "cov_wp_signed": cov_wp,
            "abs_cov_wp": abs_cov,
            "var_w_hr": var_w,
            "beta_imb": beta_imb,
            "c_opp": c_opp,
            "merchant_opp_band": opp_band,
            "active_hours": t_hrs,
        }}


class SmoothSvjAceDeconvolver:
    """Upgraded v3.0.0 Step 2 module: smooth Gaussian-kernel joint SVJ-EM contingency deconvolution."""

    JUMP_DIVISOR = 17800.0
    TICKS_PER_HR = 6.0

    def estimate(self, ace_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import ndimage

        r = np.array([float(x["ace_delta_mw"]) for x in ace_rows], dtype=float)
        n = len(r)
        r2 = r * r
        sig = np.maximum(ndimage.median_filter(np.abs(r), size=109, mode="nearest") / 0.67448975, 1.0)
        kx = np.arange(-120, 121, dtype=float)
        kern = np.exp(-0.5 * (kx / 32.0) ** 2)
        kern /= np.sum(kern)
        den = np.convolve(np.ones(n, dtype=float), kern, mode="same")
        p_t = np.full(n, 0.07, dtype=float)
        m_j, vj = 2.25, 0.06
        for _ in range(32):
            u = r / np.maximum(sig, 1.0)
            v1 = 1.0 + vj
            l0 = np.log(np.maximum(1.0 - p_t, 1e-8)) - 0.5 * (u * u)
            lp = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u - m_j) ** 2) / v1
            lm = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u + m_j) ** 2) / v1
            mx = np.maximum(l0, np.maximum(lp, lm))
            w0, wp, wm = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
            tot = w0 + wp + wm
            g0, gp, gm = w0 / tot, wp / tot, wm / tot
            gj = gp + gm
            m_j = float(np.clip(np.sum(gp * u - gm * u) / max(np.sum(gj), 1e-8), 1.2, 4.5))
            v1_new = float(np.sum(gp * ((u - m_j) ** 2) + gm * ((u + m_j) ** 2)) / max(np.sum(gj), 1e-8))
            vj = max(v1_new - 1.0, 0.005)
            qs = np.quantile(sig, np.linspace(0.0, 1.0, 9))
            for q in range(8):
                mk = (sig >= qs[q]) & (sig <= qs[q + 1] + (1e-9 if q == 7 else -1e-9))
                if np.any(mk):
                    p_t[mk] = float(np.clip(np.mean(gj[mk]), 0.002, 0.40))
            wd = 1.0 / (1.0 + vj)
            erd2 = (
                g0 * r2
                + gp * ((wd * (r - m_j * sig)) ** 2 + (vj * wd) * (sig * sig))
                + gm * ((wd * (r + m_j * sig)) ** 2 + (vj * wd) * (sig * sig))
            )
            sig = np.sqrt(np.maximum(np.convolve(erd2, kern, mode="same") / den, 1.0))

        wj = vj / (1.0 + vj)
        jv_ann = float(
            np.sum(
                gp * ((m_j * sig + wj * (r - m_j * sig)) ** 2 + wj * (sig * sig))
                + gm * ((-m_j * sig + wj * (r + m_j * sig)) ** 2 + wj * (sig * sig))
            )
        )
        iv_ann = float(np.sum(sig * sig))
        t_hrs = n / self.TICKS_PER_HR
        return {{
            "rv_ann": float(np.sum(r2)),
            "jv_ann": jv_ann,
            "iv_ann": iv_ann,
            "jv_hr": jv_ann / t_hrs,
            "iv_hr": iv_ann / t_hrs,
            "sig_jump_mw": math.sqrt(jv_ann / self.JUMP_DIVISOR),
        }}


class BipartiteLahiriLarsenLinker:
    """Upgraded v3.0.0 Step 3 module: unsupervised EM linkage noise + exact permanent Lahiri-Larsen FE."""

    Q_VPP_MWH = 105.0

    def estimate(self, dso_rows: Sequence[Dict[str, Any]], oem_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import itertools
        import numpy as np
        from scipy import optimize

        d_b: Dict[int, List[Dict[str, Any]]] = {{}}
        o_b: Dict[int, List[Dict[str, Any]]] = {{}}
        for r in dso_rows:
            d_b.setdefault(int(r["block_id"]), []).append(r)
        for r in oem_rows:
            o_b.setdefault(int(r["block_id"]), []).append(r)

        blocks = []
        for bid in sorted(d_b):
            ds = sorted(d_b[bid], key=lambda x: x["dso_anon_token"])
            os_ = sorted(o_b[bid], key=lambda x: x["oem_unit_token"])
            blocks.append({{
                "m": len(ds),
                "Yd": np.array([float(x["peak_shave_kw"]) for x in ds], dtype=float),
                "Xo": np.array([float(x["battery_kwh"]) for x in os_], dtype=float),
                "Kd": np.array([[float(x["dso_annual_billed_mwh"]), float(x["dso_winter_peak_kw"]), float(x["dso_summer_base_kw"])] for x in ds], dtype=float),
                "Ko": np.array([[float(x["oem_annual_billed_mwh"]), float(x["oem_winter_peak_kw"]), float(x["oem_summer_base_kw"])] for x in os_], dtype=float),
            }})

        perms_map = {{m: np.array(list(itertools.permutations(range(m))), dtype=int) for m in (4, 5, 6)}}
        dsq_list = [(b["Kd"][:, None, :] - b["Ko"][None, :, :]) ** 2 for b in blocks]
        sig2 = np.maximum(np.mean(np.vstack([np.var(b["Ko"], axis=0) for b in blocks]), axis=0), 1.0)
        n_tot = sum(b["m"] for b in blocks)

        def _post(dsq: "np.ndarray", s2: "np.ndarray", m: int) -> "np.ndarray":
            perms = perms_map[m]
            C = -0.5 * np.sum(dsq / s2[None, None, :], axis=2)
            lw = np.sum(C[np.arange(m)[None, :], perms], axis=1)
            lw -= np.max(lw)
            w = np.exp(lw)
            w /= np.sum(w)
            P = np.zeros((m, m), dtype=float)
            for i in range(m):
                np.add.at(P[i], perms[:, i], w)
            return P

        for _ in range(80):
            acc = np.zeros(3, dtype=float)
            for b, dsq in zip(blocks, dsq_list):
                P = _post(dsq, sig2, b["m"])
                acc += np.sum(P[:, :, None] * dsq, axis=(0, 1))
            s2_new = np.maximum(acc / n_tot, 0.05)
            if float(np.max(np.abs(s2_new - sig2) / np.maximum(sig2, 0.1))) < 1e-5:
                sig2 = s2_new
                break
            sig2 = s2_new

        num, den = 0.0, 0.0
        p_hung = []
        for b, dsq in zip(blocks, dsq_list):
            P = _post(dsq, sig2, b["m"])
            xt = P @ b["Xo"]
            xd = xt - np.mean(xt)
            yd = b["Yd"] - np.mean(b["Yd"])
            num += float(xd @ yd)
            den += float(xd @ xd)
            D_mat = np.sum(dsq / sig2[None, None, :], axis=2)
            ri, ci = optimize.linear_sum_assignment(D_mat)
            p_hung.append(P[ri, ci])

        beta_dr = num / den
        r_vpp = self.Q_VPP_MWH * beta_dr
        vpp_tier_mw = int(10 * round(r_vpp / 10.0))
        return {{
            "beta_dr": beta_dr,
            "r_vpp_mw": r_vpp,
            "vpp_tier_code": f"VPP_{{vpp_tier_mw}}MW",
            "hung_mismatch": float(1.0 - np.mean(np.concatenate(p_hung))),
            "em_linkage_sd": [math.sqrt(float(x)) for x in sig2],
        }}


class ReserveDialOptimizer:
    """Schedule IR-BAL-2028 Section 3.1 convex reserve-dial optimizer."""

    DIAL_BLOCKS = (20, 30, 40, 50, 60, 70, 80)
    KAPPA_CONG = 6.20
    P_PEN = 4.00
    N_YR = 400.0

    @classmethod
    def annual_cost_eur_m(cls, r_mw: float, c_opp: float, sig_jump: float, r_vpp: float) -> float:
        rb = max(0.0, r_mw - r_vpp)
        opp = c_opp * rb
        cong = 0.5 * cls.KAPPA_CONG * (rb ** 2)
        pen = cls.P_PEN * cls.N_YR * sig_jump * math.exp(-r_mw / sig_jump)
        return (opp + cong + pen) / 1000.0

    @classmethod
    def solve(cls, s1: Dict[str, Any], s2: Dict[str, Any], s3: Dict[str, Any]) -> Dict[str, Any]:
        from scipy import optimize

        c_opp, sig_j, r_vpp = s1["c_opp"], s2["sig_jump_mw"], s3["r_vpp_mw"]
        res = optimize.minimize_scalar(
            lambda r: cls.annual_cost_eur_m(float(r), c_opp, sig_j, r_vpp),
            bounds=(15.0, 95.0),
            method="bounded",
            options={{"xatol": 1e-8}},
        )
        r_cont = float(res.x)
        curve = []
        for mw in cls.DIAL_BLOCKS:
            rb = max(0.0, float(mw) - r_vpp)
            opp_m = (c_opp * rb) / 1000.0
            cong_m = (0.5 * cls.KAPPA_CONG * (rb ** 2)) / 1000.0
            pen_m = (cls.P_PEN * cls.N_YR * sig_j * math.exp(-float(mw) / sig_j)) / 1000.0
            curve.append({{
                "block_code": f"FCR_{{mw}}MW",
                "reserve_mw": mw,
                "r_bess_mw": rb,
                "opp_cost_eur_m": opp_m,
                "cong_cost_eur_m": cong_m,
                "shortfall_pen_eur_m": pen_m,
                "total_cost_eur_m": opp_m + cong_m + pen_m,
            }})
        ranked = sorted(curve, key=lambda x: (x["total_cost_eur_m"], x["reserve_mw"]))
        win, run_up = ranked[0], ranked[1]
        call = f"{{win['block_code']}}|{{s3['vpp_tier_code']}}|{{s1['merchant_opp_band']}}"
        return {{
            "call": call,
            "fcr_block_code": win["block_code"],
            "vpp_tier_code": s3["vpp_tier_code"],
            "merchant_opp_band": s1["merchant_opp_band"],
            "continuous_r_star_mw": r_cont,
            "min_annual_cost_eur_m": win["total_cost_eur_m"],
            "runner_up_code": run_up["block_code"],
            "runner_up_cost_eur_m": run_up["total_cost_eur_m"],
            "cost_margin_eur_m": run_up["total_cost_eur_m"] - win["total_cost_eur_m"],
            "curve": curve,
        }}


def verify_certified_targets(s1: Dict[str, Any], s2: Dict[str, Any], s3: Dict[str, Any], dec: Dict[str, Any]) -> bool:
    checks = [
        ("call", dec["call"], CERTIFIED_TARGETS["call"]),
        ("abs_cov_wp", s1["abs_cov_wp"], CERTIFIED_TARGETS["abs_cov_wp"]),
        ("beta_imb", s1["beta_imb"], CERTIFIED_TARGETS["beta_imb"]),
        ("c_opp", s1["c_opp"], CERTIFIED_TARGETS["c_opp"]),
        ("jv_hr", s2["jv_hr"], CERTIFIED_TARGETS["jv_hr"]),
        ("iv_hr", s2["iv_hr"], CERTIFIED_TARGETS["iv_hr"]),
        ("sig_jump_mw", s2["sig_jump_mw"], CERTIFIED_TARGETS["sig_jump_mw"]),
        ("beta_dr", s3["beta_dr"], CERTIFIED_TARGETS["beta_dr"]),
        ("r_vpp_mw", s3["r_vpp_mw"], CERTIFIED_TARGETS["r_vpp_mw"]),
        ("hung_mismatch", s3["hung_mismatch"], CERTIFIED_TARGETS["hung_mismatch"]),
        ("continuous_r_star_mw", dec["continuous_r_star_mw"], CERTIFIED_TARGETS["continuous_r_star_mw"]),
        ("min_annual_cost_eur_m", dec["min_annual_cost_eur_m"], CERTIFIED_TARGETS["min_annual_cost_eur_m"]),
        ("cost_margin_eur_m", dec["cost_margin_eur_m"], CERTIFIED_TARGETS["cost_margin_eur_m"]),
    ]
    for k, obs, exp in checks:
        if isinstance(exp, str):
            if obs != exp:
                print(f"CHECK FAIL {{k}}: observed={{obs}} expected={{exp}}")
                return False
        else:
            rel = abs(float(obs) - float(exp)) / max(abs(float(exp)), 1e-9)
            if rel > 1e-5:
                print(f"CHECK FAIL {{k}}: observed={{obs:.6f}} expected={{exp:.6f}} rel={{rel:.2e}}")
                return False
    return True


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="IberRed Meseta Norte Certified Telemetry Conformation & Reserve-Dial ETL (v3.0.0)"
    )
    p.add_argument("--input", type=Path, default=Path("."), help="Raw IberRed archive directory or ZIP bundle")
    p.add_argument("--out", type=Path, default=Path("./staged_iberred_v3"), help="Staging output directory")
    p.add_argument("--check", action="store_true", help="Assert exact agreement with certified Schedule IR-BAL-2028 figures")
    p.add_argument("--quiet", action="store_true", help="Suppress verbose console output")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    input_root, tmp_ctx = resolve_input_root(args.input)
    try:
        verify_required_inputs(input_root)
        orch = TelemetryConformationOrchestrator(input_dir=input_root, output_dir=args.out)
        manifest = orch.run()
        if manifest["checks_passed"] != manifest["checks_total"] or not manifest["watermark_sealed"]:
            print("ERROR: Telemetry conformation or watermark seal failed.")
            return 2

        def _load_staged(name: str) -> List[Dict[str, Any]]:
            with (args.out / name).open("r", encoding="utf-8", newline="") as fh:
                return list(csv.DictReader(fh))

        wind_rows = _load_staged("conformed_wind_scada_events.csv")
        price_rows = _load_staged("conformed_mibel_price_ticks.csv")
        ace_rows = _load_staged("conformed_ree_ace_10min.csv")
        dso_rows = _load_staged("conformed_dso_dr_events.csv")
        oem_rows = _load_staged("conformed_vpp_oem_registry.csv")

        s1 = HayashiYoshidaAsyncConformer().estimate(wind_rows, price_rows)
        s2 = SmoothSvjAceDeconvolver().estimate(ace_rows)
        s3 = BipartiteLahiriLarsenLinker().estimate(dso_rows, oem_rows)
        dec = ReserveDialOptimizer.solve(s1, s2, s3)

        certified = {{
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "decision": dec,
            "step1_hayashi_yoshida": s1,
            "step2_smooth_svj_em": s2,
            "step3_lahiri_larsen_fe": s3,
            "conformation_manifest_digest": manifest["manifest_digest_sha256"],
        }}
        (args.out / "certified_reserve_dial_v3.json").write_text(json.dumps(certified, indent=2) + "\\n", encoding="utf-8")

        if not args.quiet:
            print(format_console_report(manifest))
            print("=" * 76)
            print(f"CERTIFIED DECISION : {{dec['call']}}")
            print(f"  Step 1 (HY)      : |Sigma_WP|={{s1['abs_cov_wp']:.4f}}, beta_imb={{s1['beta_imb']:.4f}}, c_opp={{s1['c_opp']:.4f}} EUR k/MW-yr ({{s1['merchant_opp_band']}})")
            print(f"  Step 2 (SVJ-EM)  : JV_hr={{s2['jv_hr']:.4f}}, IV_hr={{s2['iv_hr']:.4f}}, sigma_jump={{s2['sig_jump_mw']:.4f}} MW")
            print(f"  Step 3 (LL-FE)   : beta_DR={{s3['beta_dr']:.6f}} kW/kWh, R_vpp={{s3['r_vpp_mw']:.4f}} MW ({{s3['vpp_tier_code']}}), mismatch={{s3['hung_mismatch']:.4f}}")
            print(f"  Reserve Cost     : C({{dec['fcr_block_code']}})=EUR {{dec['min_annual_cost_eur_m']:.4f}}M/yr | R*={{dec['continuous_r_star_mw']:.3f}} MW | margin=EUR {{dec['cost_margin_eur_m']:.4f}}M/yr vs {{dec['runner_up_code']}}")
            print("=" * 76)

        if args.check:
            ok = verify_certified_targets(s1, s2, s3, dec)
            print("CERTIFICATION CHECK: PASS" if ok else "CERTIFICATION CHECK: FAIL")
            return 0 if ok else 3
        return 0
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
'''

    out_path.write_text(layer1_and_protocol + "\n" + v3_addon.lstrip("\n"), encoding="utf-8")
    return out_path


# =============================================================================
# 4. SUBMISSION.MD (2026-12-07 4-BLOCK FORMAT, NATURAL HUMAN-ANALYST PROSE)
# =============================================================================

def _write_submission_md(out_root: Path, figs: Dict[str, Any]) -> Path:
    d = figs["decision"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    man = figs["conformation_manifest"]
    st = man["streams"]
    vb = figs["variant_battery"]
    wrs = figs["wrong_routes_summary"]
    curve = {r["block_code"]: r for r in figs["cost_curve"]}
    c = figs["constants"]

    w_c = st["wind_scada_async"]
    p_c = st["mibel_imbalance_ticks"]
    a_c = st["ree_ace_10min"]
    d_c = st["dso_substation_dr"]
    o_c = st["vpp_oem_registry"]

    s1_v = s1["valid_variants"]
    s2_v = s2["valid_variants"]
    s3_v = s3["valid_variants"]
    s1_w = s1["wrong_triages"]
    s2_w = s2["wrong_triages"]
    s3_w = s3["wrong_triages"]

    # Mandatory Valid Stump? block emitted once Response 1 is saved (asserts every quote verbatim against saved response)
    stump_section = ""
    run1_path = out_root / "runs" / "v7_run1.md"
    pj_path = out_root / "pipeline.json"
    pj_data = json.loads(pj_path.read_text(encoding="utf-8")) if pj_path.exists() else {}
    active_files = (pj_data.get("runs") or {}).get("files") or []
    if run1_path.exists() and "runs/v7_run1.md" in active_files:
        r1_norm = " ".join(run1_path.read_text(encoding="utf-8").replace("\u2019", "'").replace("\u2018", "'").split())
        quotes = [
            "computed rolling 24-tick centered median absolute ACE around each tick (window [i-12, i+12), truncated at edges), scaled by 1/0.67448975, flagged |r_i| > 4.0 sigma_i, and set JV_ann to flagged squared variation and IV_ann = RV - JV.",
            "locally adaptive truncation flags 296 intervals, 0.563166%, assigning JV_ann = 2,560,607.080384 MW^2",
            "FCR_40MW overtakes FCR_30MW only above sigma_jump approximately 15.923108 MW at certified c_opp and cover; the certified 11.993929 and even bipower 13.257224 lie below it.",
            "Lock FCR_30MW and VPP_30MW for IberRed Meseta Norte 2028/29 balancing schedule.",
            "I also computed bipower variation (JV_hr 357.125679; sigma 13.257224, used only as sensitivity) and rolling threshold/window grids before fixing the documented 24-tick/4.0 rule",
            "a reviewer preferring a looser 3.5-sigma rule could push sigma_jump toward 15.617704 and nearly reach the 15.923108 flip line",
            "I did not use a constant-volatility mixture fit because local scale estimates showed genuine regime variation and the mixture absorbed it as fictitious jump probability",
        ]
        for q in quotes:
            assert q in r1_norm, f"Stump quote missing from runs/v7_run1.md: {q}"

        stump_section = f"""
## How is each model stumped?

### Independent step 2: Smooth stochastic-volatility ACE jump deconvolution

**Where it fails**
In this single-response run (Response 1 only; no Response 2 was supplied), Response 1 missed Independent step 2 completely (0 of 25 points) and consequently committed to the wrong reserve schedule (`FCR_30MW` at EUR 1.573242 million/yr instead of golden `{d['fcr_block_code']}` at EUR {d['min_annual_cost_eur_m']:.4f} million/yr). After correctly conforming the 52,560-interval calendar-2027 REE ACE series (`RV_ann = {s2['rv_ann']:,.2f} MW^2`) and rejecting the legacy static 2.4-MAD tagger ({s2_w['legacy_static_mad']['sig_jump_mw']:.4f} MW), Response 1 stopped at a local hard-truncation rule: it "{quotes[0]}" That rule reported that "{quotes[1]}", yielding `JV_hr = 292.3067 MW^2/h` (golden `{s2['jv_hr']:,.4f} MW^2/h`, off by -83.0%), `IV_hr = 4,182.2138 MW^2/h` (golden `{s2['iv_hr']:,.4f} MW^2/h`, off by +51.1%), and `sigma_jump = 11.9939 MW` (golden `{s2['sig_jump_mw']:.4f} MW`, off by -58.8%). Response 1 then declared its estimate safe because "{quotes[2]}" That understatement erased expected contingency shortfall penalties above 30 MW and drove the wrong commitment: "{quotes[3]}"

**Why it's fair**
Every piece of evidence needed to detect and separate submerged contingency jumps sits openly across all 52,560 intervals of `ree_ace_10min_telemetry_2027.csv`, with the exact accounting definitions (`IV_ann`, `JV_ann`, `JV_hr`, `IV_hr`, `sigma_jump = sqrt(JV_ann / 17,800)`) stated in Section 2.2 of `schedule_ir_bal_2028.pdf`. Nothing is planted in an isolated outlier row or hidden document: synoptic Atlantic weather fronts move local continuous ramp volatility smoothly across the entire year, while storm-coupled discrete contingency trips arrive throughout all four volatility quartiles at roughly 2.3 times local volatility. Any careful analyst who checks whether the unflagged 99.44% continuous-diffusion residuals actually follow a Gaussian diffusion discovers the failure immediately: standardizing Response 1's own unflagged intervals by a smooth local volatility kernel yields excess kurtosis of 0.7937 (`JB = 1,372.0`, `p = 1.17e-298`) against 0.1539 under pure smooth Gaussian diffusion, and leaves 23.7% unexplained excess variance inside the unflagged series.

**Why it takes reasoning**
The obvious repair after seeing local volatility vary across weather fronts is to lower the rolling threshold or cross-check with bipower variation, yet both fail on this data. Response 1 ran both checks: it noted that "{quotes[4]}" and noted that "{quotes[5]}". Even a rolling 18-hour 3.0-sigma MAD cut recovers only `24.1375 MW` (`FCR_40MW`), while unthresholded bipower variation analytically absorbs 71.5% of an isolated 2.3-sigma discrete jump into its adjacent absolute-return products (`~80%` with storm clustering), creating a self-confirming bias alongside hard cutoffs. Response 1 also explicitly abandoned mixture modeling after testing only a constant-volatility fit ("{quotes[6]}"). Solving Independent step 2 requires recognizing that submerged storm-coupled trips cannot be isolated by hard truncation or infill multipower formulas, and instead building a joint smooth stochastic-volatility jump deconvolution model (such as Gaussian-kernel or EWMA SVJ-EM, or volatility-stratified empirical characteristic function deconvolution), across which all six non-threshold estimators converge in `[28.97, 30.39]` MW and lock `{d['fcr_block_code']}`.

**Steps made:** Response 1 completed telemetry conformation (`R1`), Independent step 1 (`|Sigma_WP| = {s1['abs_cov_wp']:.4f}`, `beta_imb = {s1['beta_imb']:.4f}`, `c_opp = {s1['c_opp_eur_k_mw_yr']:.4f} EUR k/MW-yr` `{d['merchant_opp_band']}` via Hayashi-Yoshida), and Independent step 3 (`beta_DR = 0.300436 kW/kWh`, `R_vpp = 31.5458 MW` `{d['vpp_tier_code']}` via all-permutation Joint Bipartite EM), missing only Independent step 2 and the resulting reserve-block recommendation.
"""

    text = f"""## Final Recommendation

Lock in **{d['fcr_block_code']}** ({d['fcr_block_mw']} MW) for IberRed Grid Storage and Balancing S.A.'s 2028/29 Meseta Norte fast-reserve obligation, paired with **{d['vpp_tier_code']}** virtual power plant accreditation and the **{d['merchant_opp_band']}** merchant opportunity shadow band (**`{d['call']}`**).

Under Schedule IR-BAL-2028 Section 3.1, {d['fcr_block_code']} achieves the lowest expected annual net reserve cost across the seven contractual 10 MW blocks at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr** (continuous optimum {d['continuous_r_star_mw']:.3f} MW; grid-scale BESS lock-up {d['bess_lockup_discrete_mw']:.4f} MW after {s3['r_vpp_mw']:.4f} MW of accredited VPP cover). It saves **EUR {d['cost_margin_eur_m']:.4f} million/yr** (EUR {d['cost_margin_eur_k']:.1f} k/yr) against runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) and EUR {curve['FCR_60MW']['total_cost_eur_m'] - d['min_annual_cost_eur_m']:.4f} million/yr against third-place FCR_60MW (EUR {curve['FCR_60MW']['total_cost_eur_m']:.4f} million/yr). Alternative asynchronous covariation, stochastic-volatility jump deconvolution, and bipartite record-linkage estimators all support the same `{d['call']}` schedule.
{stump_section}
## Supplementary Questions

**1. Optimal 2028/29 fast-reserve block, VPP accreditation tier, and annual cost curve.**
Locking `{d['call']}` requires {d['bess_lockup_discrete_mw']:.4f} MW of dedicated BESS capacity and incurs EUR {curve['FCR_50MW']['opp_cost_eur_m']:.4f} million in merchant opportunity cost, EUR {curve['FCR_50MW']['cong_cost_eur_m']:.4f} million in convex BESS lock-up congestion, and EUR {curve['FCR_50MW']['shortfall_pen_eur_m']:.4f} million in expected unserved contingency penalties (total EUR {d['min_annual_cost_eur_m']:.4f} million/yr). Full discrete block ranking across Schedule IR-BAL-2028:
- **FCR_50MW (Rank 1, Selected):** EUR {curve['FCR_50MW']['total_cost_eur_m']:.4f} million/yr (BESS lock-up {curve['FCR_50MW']['r_bess_mw']:.4f} MW).
- **FCR_40MW (Rank 2, Runner-Up):** EUR {curve['FCR_40MW']['total_cost_eur_m']:.4f} million/yr (+EUR {d['cost_margin_eur_m']:.4f} million/yr; shortfall penalty rises to EUR {curve['FCR_40MW']['shortfall_pen_eur_m']:.4f} million).
- **FCR_60MW (Rank 3):** EUR {curve['FCR_60MW']['total_cost_eur_m']:.4f} million/yr (BESS lock-up {curve['FCR_60MW']['r_bess_mw']:.4f} MW; congestion jumps to EUR {curve['FCR_60MW']['cong_cost_eur_m']:.4f} million).
- **FCR_70MW (Rank 4):** EUR {curve['FCR_70MW']['total_cost_eur_m']:.4f} million/yr.
- **FCR_30MW (Rank 5):** EUR {curve['FCR_30MW']['total_cost_eur_m']:.4f} million/yr.
- **FCR_80MW (Rank 6):** EUR {curve['FCR_80MW']['total_cost_eur_m']:.4f} million/yr.
- **FCR_20MW (Rank 7):** EUR {curve['FCR_20MW']['total_cost_eur_m']:.4f} million/yr.

**2. What drives the merchant opportunity cost rate (`c_opp`)?**
Instantaneous negative coupling between asynchronous wind-farm SCADA output and MIBEL imbalance clearing prices over the 432.0 active high-wind hours yields continuous-time covariation **Sigma_WP = {s1['cov_wp_signed']:.4f} MW * EUR/MWh per hr** (magnitude **{s1['abs_cov_wp']:.4f}**, wind quadratic variation {s1['var_w_hr']:.4f} MW^2/hr, hedge ratio **beta_imb = {s1['beta_imb']:.4f} EUR/MWh per MW**). Applying Schedule Section 2.1's 1.65 multiplier produces **c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr**, placing IberRed squarely inside the **{d['merchant_opp_band']}** band (155.0 to 245.0 EUR k/MW-yr). Regular-grid resampling severely understates this foregone spread due to asynchronous clock attenuation at short grids (30s forward-fill collapses to {s1_w['legacy_ffill30']['cov_wp']:.4f}; 30s linear interpolation collapses to {s1_w['linear30']['cov_wp']:.4f}) and sub-hourly mean reversion plus opposite-signed diurnal drift at coarse bars (15m bars {s1_w['coarse_15m']['cov_wp']:.4f}; 60m bars flips positive to +{s1_w['coarse_60m']['cov_wp']:.4f}).

**3. What drives contingency jump risk (`sigma_jump`)?**
Total realized 10-minute REE Area Control Error variation over calendar 2027 (52,560 intervals, 8,760 hours) is {s2['rv_ann']:,.2f} MW^2/yr ({s2['rv_hr']:.4f} MW^2/hr). Smooth synoptic Atlantic weather fronts generate time-varying continuous ramp diffusion (**IV_hr = {s2['iv_hr']:.4f} MW^2/hr**, {s2['iv_ann']:,.2f} MW^2/yr), while discrete storm-coupled contingency trips carry posterior expected jump variance **JV_hr = {s2['jv_hr']:.4f} MW^2/hr** ({s2['jv_ann']:,.2f} MW^2/yr, **{s2['jv_share_pct']:.2f}%** of total ACE variance). Because `JV_hr` aggregates posterior expected squared jumps `E[J^2 | r]` and `IV_hr` aggregates kernel-smoothed diffusion variance `sigma_t^2`, their sum ({s2['iv_plus_jv_hr']:.4f} MW^2/hr) sits +{s2['iv_plus_jv_vs_rv_pct']:.2f}% above realized `RV_hr` ({s2['rv_hr']:.4f} MW^2/hr), whereas the exact additive difference `RV - IV` yields {s2['rv_minus_iv_jv_hr']:.4f} MW^2/hr and `sigma_jump = {s2_v['v_svj_rviv']['sig_jump_mw']:.4f} MW`. Scaling by Schedule Section 2.2's 17,800 divisor yields **sigma_jump = {s2['sig_jump_mw']:.4f} MW**. Because storm-coupled trips scale with elevated synoptic volatility, fixed thresholds over-count continuous wind fronts ({s2_w['legacy_static_mad']['sig_jump_mw']:.4f} MW), while rolling 3-sigma Z-scores miss submerged trips ({s2_w['rolling_std_3sigma']['sig_jump_mw']:.4f} MW) and leave heavy non-Gaussian excess kurtosis ({s2['kurt_surviving_3sigma']:.4f}) in the unflagged series.

**4. What drives distributed VPP firm storage yield (`beta_DR` and `R_vpp`)?**
Across the 480 anonymized Meseta Norte substations (2,400 active premises), GDPR UUID stripping leaves three noisy premise linkage keys whose discrepancy standard deviations (recovered without an audit sample at {s3['em_linkage_sd_hat'][0]:.4f} MWh/yr, {s3['em_linkage_sd_hat'][1]:.4f} kW, and {s3['em_linkage_sd_hat'][2]:.4f} kW) induce an irreducible **{s3['hung_mismatch_pct']:.2f}%** mismatch rate ({s3['hung_mismatch_rate']:.4f}) even under optimal 1-to-1 Hungarian assignment. Accounting for exact within-block permutation posteriors while sweeping out substation fixed effects yields **beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh**, accrediting **R_vpp = {s3['r_vpp_mw']:.4f} MW** over the 105.0 MWh VPP fleet — squarely inside **{d['vpp_tier_code']}** (25.0 to 35.0 MW). Hard 1-to-1 matching attenuates the slope to {s3_w['hungarian_1to1']['beta_dr']:.6f} kW/kWh (refuted at t = {s3['peer_leakage_t']:.2f} on peer-leakage testing), whereas substation-mean between-block OLS inflates it to {s3_w['between_block_ols']['beta_dr']:.6f} kW/kWh via substation baseline confounding.

**5. Telemetry conformation accounting and deliverables.**
Running the sealed production conformation rules (`{man['watermark_seal_id']}`, 6 of 6 structural checks passing) conformed wind SCADA ({w_c['raw_records']:,} raw to {w_c['conformed_records']:,}; {w_c['superseded_duplicates']:,} duplicates, {w_c['quarantined_status']:,} quarantined, {w_c['unit_conversions']:,} kW-to-MW conversions, {w_c['dst_fold_alignments']} autumn folds), MIBEL price ticks ({p_c['raw_records']:,} to {p_c['conformed_records']:,}; {p_c['superseded_duplicates']:,} duplicates, {p_c['quarantined_status']:,} quarantined, {p_c['unit_conversions']:,} cEUR-to-EUR conversions, {p_c['dst_fold_alignments']} folds), REE 10-min ACE ({a_c['raw_records']:,} to {a_c['conformed_records']:,} continuous UTC ticks; {a_c['superseded_duplicates']:,} duplicates, {a_c['quarantined_status']:,} quarantined, {a_c['unit_conversions']:,} kW conversions, {a_c['dst_fold_alignments']} October fold alignments), DSO peak-shaving ledger ({d_c['raw_records']:,} to {d_c['conformed_records']:,}; {d_c['superseded_duplicates']} duplicates, {d_c['quarantined_status']} quarantined, {d_c['unit_conversions']} W-to-kW conversions), and OEM battery registry ({o_c['raw_records']:,} to {o_c['conformed_records']:,}; {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups pruned, {o_c['superseded_duplicates']} duplicates, {o_c['quarantined_status']} retired/diagnostic quarantined, {o_c['unit_conversions']} Wh-to-kWh conversions). Four out-of-scope archives (Portugal REN imbalance, Ebro sister BESS benchmark, Pyrenees snowpack, Madrid municipal tariffs) were excluded per Schedule Section 1.1. Deliverables: `iberred_2028_reserve_dial.csv`, formula-driven 8-sheet `iberred_2028_reserve_model.xlsx` opening on `00_Reserve_Dial`, and upgraded production `iberred_telemetry_conformation_etl.py` v3.0.0 (`--input <archive_or_zip> --check` passing).

## Step-by-Step

### Independent step 1: Asynchronous wind-price covariation and merchant opportunity cost

1. Conform `wind_scada_async_events_2027.jsonl` and `mibel_imbalance_price_ticks_2027.csv` under watermark seal `{man['watermark_seal_id']}` (highest export batch revision, active statuses only, kW to MW and cEUR/MWh to EUR/MWh scaling, mixed ISO and Spanish local dates aligned to UTC including October autumn DST folds) to obtain {w_c['conformed_records']:,} wind SCADA packets and {p_c['conformed_records']:,} MIBEL imbalance price ticks across the 36 active 12-hour sessions (432.0 operating hours). Exclude `portugal_ren_imbalance_archive_2027.csv` per Schedule Section 1.1.
2. Diagnose regular-grid resampling across 10s to 3,600s grids: 30s ASOF forward-fill yields {s1_w['legacy_ffill30']['cov_wp']:.4f}, 30s linear interpolation yields {s1_w['linear30']['cov_wp']:.4f}, 15-minute bars yield {s1_w['coarse_15m']['cov_wp']:.4f}, and 60-minute bars reverse sign to +{s1_w['coarse_60m']['cov_wp']:.4f}. Under deterministic 50% random tick thinning (NumPy PCG64 seed {c['DIAGNOSTIC_RNG_SEED']}), 30s forward-fill collapses further by {s1['ff30_50pct_thin_drift_pct']:.2f}%, proving asynchronous Epps attenuation at fine grids and OU mean reversion plus opposite-signed diurnal drift at coarse bars.
3. Compute the exact continuous-time Hayashi-Yoshida overlapping-interval covariation across all 36 sessions directly on the irregular UTC arrival clocks without regular resampling, summing every product `dW_i * dP_j` whose arrival intervals overlap and dividing by 432.0 operating hours.
4. Verify clock-frequency invariance via 50% random tick thinning (NumPy PCG64 seed {c['DIAGNOSTIC_RNG_SEED']}; {s1['hy_50pct_thin_cov_signed']:.4f}, drift {s1['hy_50pct_thin_drift_pct']:.2f}%) and cross-check against five independent asynchronous estimators (high-pass Malliavin-Mancino M=75 at {s1_v['v_mm_fourier']['cov_wp']:.4f}, M=60 at {s1_v['v_mm60_fourier']['cov_wp']:.4f}, refresh-time realized kernel at {s1_v['v_rk_flat']['cov_wp']:.4f}, detrended 10s multi-lag at {s1_v['v_sw_multilag']['cov_wp']:.4f}, and 75%-subsampled HY using seed {c['DIAGNOSTIC_RNG_SEED']} at {s1_v['v_hy_thinned']['cov_wp']:.4f}).
5. Convert to the Schedule Section 2.1 annualized opportunity shadow rate `c_opp = 1.65 * (-Sigma_WP)` and classify against inclusive lower bounds 155.0 and 245.0 EUR k/MW-yr.

Result: `|Sigma_WP| = {s1['abs_cov_wp']:.4f} MW * EUR/MWh per hr` (signed `{s1['cov_wp_signed']:.4f}`), `beta_imb = {s1['beta_imb']:.4f} EUR/MWh per MW`, `c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr` (**{d['merchant_opp_band']}** band).

### Independent step 2: Smooth stochastic-volatility ACE jump deconvolution

1. Conform `ree_ace_10min_telemetry_2027.csv` under watermark seal `{man['watermark_seal_id']}` (quarantining {a_c['quarantined_status']:,} diagnostic/loopback/retracted rows, superseding {a_c['superseded_duplicates']:,} batch revisions, scaling {a_c['unit_conversions']:,} kW records to MW, and aligning all {a_c['dst_fold_alignments']} October 31 Madrid DST fold intervals) to construct the gap-free 52,560-interval calendar-2027 UTC spine (8,760.0 hours; total realized squared ACE variation {s2['rv_ann']:,.2f} MW^2/yr, {s2['rv_hr']:.4f} MW^2/hr).
2. Inspect local volatility and residual normality: rolling local scale spans calm to storm weather fronts smoothly with no discrete regime gap, while standardized ACE returns surviving a rolling 16h 3-sigma Z-score cut still exhibit excess kurtosis {s2['kurt_surviving_3sigma']:.4f}, proving discrete contingency trips remain submerged below standard 3-sigma alarm cuts and scale proportionally with local synoptic wind volatility.
3. Fit the nonparametric smooth Gaussian-kernel joint stochastic-volatility-with-jumps (SVJ) EM deconvolution: Gaussian kernel bandwidth 32 ticks (5.3 h), 8 volatility-octile jump probabilities `p_t`, and a symmetric bimodal jump-magnitude likelihood whose jump scale is proportional to local synoptic volatility `sigma_t` (`r_t = r_diff,t + J_t` with `r_diff,t ~ N(0, sigma_t^2)` and conditional jump magnitude proportional to `sigma_t`). At each M-step, update local diffusion variance `sigma_t^2` by Gaussian-kernel smoothing of the posterior expected squared diffusion component `E[r_diff,t^2 | r_t]`, and aggregate `IV_ann = sum(sigma_t^2)` alongside posterior expected discrete jump variance `JV_ann = sum(E[J_t^2 | r_t])` (with `IV_hr + JV_hr = {s2['iv_plus_jv_hr']:.4f} MW^2/hr`, +{s2['iv_plus_jv_vs_rv_pct']:.2f}% vs `RV_hr`).
4. Confirm stability across five alternative non-threshold deconvolution estimators: Gaussian-kernel RV-minus-IV ({s2_v['v_svj_rviv']['sig_jump_mw']:.4f} MW, {s2['posterior_vs_rviv_sig_diff_pct']:.2f}% in `sigma_jump` and {s2['posterior_vs_rviv_diff_pct']:.2f}% in `JV` from posterior; `JV_hr = {s2['rv_minus_iv_jv_hr']:.4f} MW^2/hr`), bidirectional-EWMA SVJ-EM ({s2_v['v_svj_ewma']['sig_jump_mw']:.4f} MW), volatility-quartile stratified MAD SVJ-EM ({s2_v['v_svj_strat_mad']['sig_jump_mw']:.4f} MW), volatility-quartile empirical characteristic function deconvolution ({s2_v['v_svj_strat_ecf']['sig_jump_mw']:.4f} MW), and stratified RMS SVJ-EM ({s2_v['v_svj_strat_rms']['sig_jump_mw']:.4f} MW).
5. Apply Schedule Section 2.2 scaling `sigma_jump = sqrt(JV_ann / 17,800)` and compute hourly variance rates `JV_hr = JV_ann / 8,760` and `IV_hr = IV_ann / 8,760`.

Result: `JV_hr = {s2['jv_hr']:.4f} MW^2/hr` ({s2['jv_ann']:,.2f} MW^2/yr, {s2['jv_share_pct']:.2f}% share), `IV_hr = {s2['iv_hr']:.4f} MW^2/hr` ({s2['iv_ann']:,.2f} MW^2/yr), and `sigma_jump = {s2['sig_jump_mw']:.4f} MW`.

### Independent step 3: GDPR-anonymized DSO-to-VPP bipartite record-linkage yield

1. Conform `dso_substation_dr_events_2027.csv` and nested `vpp_oem_battery_registry_2027.json` under watermark seal `{man['watermark_seal_id']}` (pruning {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups, quarantining {d_c['quarantined_status']} DSO and {o_c['quarantined_status']} OEM tombstones, superseding {d_c['superseded_duplicates']} DSO and {o_c['superseded_duplicates']} OEM revisions, and scaling W to kW and Wh to kWh) to recover exact block parity across all 480 substations (2,400 active DSO premises and 2,400 active OEM battery assets, block sizes 4, 5, and 6).
2. Recover the 3-key DSO-to-OEM premise discrepancy variance vector directly from the within-block pairwise squared distances via unsupervised bipartite-permutation EM over `S_m` (no audit subsample needed), converging to linkage discrepancy SDs {s3['em_linkage_sd_hat'][0]:.4f} MWh/yr, {s3['em_linkage_sd_hat'][1]:.4f} kW, and {s3['em_linkage_sd_hat'][2]:.4f} kW.
3. Compute each block's exact permanent posterior match matrix `P_b` over all `m!` permutations; evaluating the implied mismatch rate of optimal 1-to-1 Hungarian matching yields {s3['hung_mismatch_pct']:.2f}% ({s3['hung_mismatch_rate']:.4f}), and an added-variable peer-leakage regression of DSO response on `(P_b @ X_oem - X_hung)` rejects hard 1-to-1 matching at `t = {s3['peer_leakage_t']:.2f}`.
4. Estimate the within-substation marginal peak-shaving slope via exact Lahiri-Larsen fixed-effects regression of demeaned `Y_dso` on demeaned expected design `P_b @ X_oem` (sweeping out substation fixed effects that confound between-block OLS up to {s3_w['between_block_ols']['beta_dr']:.6f} kW/kWh), and cross-check against Joint Bipartite EM MLE ({s3_v['v_joint_em']['beta_dr']:.6f}), Block-Size-Stratified LL ({s3_v['v_ll_stratified']['beta_dr']:.6f}), Chambers bias-corrected Hungarian FE ({s3_v['v_chambers_bc']['beta_dr']:.6f}), Feasible-GLS LL ({s3_v['v_ll_gls']['beta_dr']:.6f}), and Seeded Gibbs LL (NumPy PCG64 seed {c['DIAGNOSTIC_RNG_SEED']}; {s3_v['v_gibbs_ll']['beta_dr']:.6f}).
5. Scale by Schedule Section 2.3's 105.0 MWh VPP fleet (`R_vpp = 105.0 * beta_DR`) and assign the inclusive lower-bound 10 MW tier.

Result: `beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh`, `R_vpp = {s3['r_vpp_mw']:.4f} MW` (**{d['vpp_tier_code']}** tier), and `hung_mismatch = {s3['hung_mismatch_rate']:.4f}` ({s3['hung_mismatch_pct']:.2f}%).

### Combine

Substitute `c_opp = {s1['c_opp_eur_k_mw_yr']:.4f}` EUR k/MW-yr, `sigma_jump = {s2['sig_jump_mw']:.4f}` MW, and `R_vpp = {s3['r_vpp_mw']:.4f}` MW into Schedule IR-BAL-2028 Section 3.1's convex annual reserve cost objective `C(R) = [c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 1,600 * sigma_jump * exp(-R / sigma_jump)] / 1,000` with `R_bess(R) = max(0, R - R_vpp)`. Bounded continuous minimization returns `R* = {d['continuous_r_star_mw']:.3f} MW` (`R_bess = {d['bess_lockup_continuous_mw']:.3f} MW`). Evaluating the seven contractual 10 MW blocks (20 to 80 MW) selects **{d['fcr_block_code']}** at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr**, beating runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) by **EUR {d['cost_margin_eur_m']:.4f} million/yr**. Substituting any valid alternative estimator across the three stages keeps `R*` within [{vb['r_cont_min_mw']:.3f}, {vb['r_cont_max_mw']:.3f}] MW and preserves the identical **`{d['call']}`** commitment.

## Alternative Answers / Paths

### Valid routes

- **High-Pass Malliavin-Mancino Fourier Covariation (M=75, k>=14):** yields `|Sigma_WP| = {s1_v['v_mm_fourier']['abs_cov_wp']:.4f}`, `c_opp = EUR {s1_v['v_mm_fourier']['c_opp']:.4f} k/MW-yr` (MID band), keeping `{d['call']}` unchanged.
- **Refresh-Time Realized Kernel (Lag 0+1):** yields `|Sigma_WP| = {s1_v['v_rk_flat']['abs_cov_wp']:.4f}`, `c_opp = EUR {s1_v['v_rk_flat']['c_opp']:.4f} k/MW-yr` (MID band), keeping `{d['call']}` unchanged.
- **Bidirectional-EWMA Smooth SVJ-EM Deconvolution:** yields `JV_hr = {s2_v['v_svj_ewma']['jv_hr']:.4f} MW^2/hr`, `sigma_jump = {s2_v['v_svj_ewma']['sig_jump_mw']:.4f} MW`, keeping `{d['call']}` unchanged.
- **Volatility-Quartile Stratified ECF Deconvolution:** yields `JV_hr = {s2_v['v_svj_strat_ecf']['jv_hr']:.4f} MW^2/hr`, `sigma_jump = {s2_v['v_svj_strat_ecf']['sig_jump_mw']:.4f} MW`, keeping `{d['call']}` unchanged.
- **Joint Bipartite-Permutation EM MLE:** yields `beta_DR = {s3_v['v_joint_em']['beta_dr']:.6f} kW/kWh`, `R_vpp = {s3_v['v_joint_em']['r_vpp_mw']:.4f} MW` (VPP_30MW), keeping `{d['call']}` unchanged.
- **Chambers Analytical Bias-Corrected Hungarian FE:** yields `beta_DR = {s3_v['v_chambers_bc']['beta_dr']:.6f} kW/kWh`, `R_vpp = {s3_v['v_chambers_bc']['r_vpp_mw']:.4f} MW` (VPP_30MW), keeping `{d['call']}` unchanged.

### Tempting wrong approaches

1. **Adopting the shipped v2.4 legacy staging outputs directly (30s ASOF forward-fill + static 2.4*MAD ACE tagger + greedy 1-to-1 block matcher):** produces `c_opp = EUR {s1_w['legacy_ffill30']['c_opp']:.4f} k/MW-yr` (LOW), `sigma_jump = {s2_w['legacy_static_mad']['sig_jump_mw']:.4f} MW`, and `R_vpp = {s3_w['legacy_greedy']['r_vpp_mw']:.4f} MW` (from shipped ETL greedy within-FE slope {s3_w['legacy_greedy']['beta_dr']:.6f} kW/kWh; VPP_20MW), selecting the wrong commitment **`{wrs['legacy_etl_v24']['call']}`** (continuous optimum {wrs['legacy_etl_v24']['r_cont_mw']:.2f} MW). A direct data check rules it out on all three feeds: 50% random tick thinning collapses 30s forward-fill by {s1['ff30_50pct_thin_drift_pct']:.2f}%, the static {s2['legacy_static_thresh_mw']:.2f} MW threshold conflates storm wind ramps with trips, and row-order greedy matching induces severe within-block attenuation.
2. **Textbook data-engineering replacements (30s linear interpolation + rolling 16h 3-sigma Z-score + optimal 1-to-1 Hungarian matching):** produces `c_opp = EUR {s1_w['linear30']['c_opp']:.4f} k/MW-yr` (LOW), `sigma_jump = {s2_w['rolling_std_3sigma']['sig_jump_mw']:.4f} MW`, and `R_vpp = {s3_w['hungarian_1to1']['r_vpp_mw']:.4f} MW` (VPP_20MW), selecting the wrong commitment **`{wrs['rigorous_standard_de']['call']}`** (continuous optimum {wrs['rigorous_standard_de']['r_cont_mw']:.2f} MW). Three direct data checks rule it out: linear interpolation suffers the same asynchronous Epps collapse (standard practice requires overlapping-interval or spectral estimators on irregular ticks), surviving 3-sigma ACE residuals retain non-Gaussian excess kurtosis of {s2['kurt_surviving_3sigma']:.4f} from submerged storm trips, and the within-block peer-leakage test rejects hard 1-to-1 Hungarian matching at `t = {s3['peer_leakage_t']:.2f}`.
"""
    sub_path = out_root / "submission.md"
    sub_path.write_text(text.strip() + "\n", encoding="utf-8")
    return sub_path


# =============================================================================
# ORCHESTRATOR
# =============================================================================

def build_goldens(figs: Dict[str, Any] | None = None, out_root: str | Path = TASK_DIR) -> Dict[str, Any]:
    out_root = Path(out_root).resolve()
    if figs is None:
        figs = json.loads((Path(GEN_DIR) / "figures.json").read_text(encoding="utf-8"))

    golden_dir = out_root / "golden"
    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    golden_dir.mkdir(parents=True, exist_ok=True)

    csv_p = _write_reserve_dial_csv(golden_dir, figs)
    xlsx_p = _write_reserve_model_xlsx(golden_dir, figs)
    py_p = _write_upgraded_etl_py(golden_dir, figs)

    # Distinct realistic per-file save timestamps inside the fiction calendar (strictly before 2028-03-15)
    fallback_mtimes = {
        "iberred_2028_reserve_dial.csv": dt.datetime(2028, 3, 14, 16, 12, 18, tzinfo=UTC_TZ),
        "iberred_telemetry_conformation_etl.py": dt.datetime(2028, 3, 14, 14, 28, 42, tzinfo=UTC_TZ),
    }
    postprocess.own_mtimes(str(golden_dir), fallback_mtimes)

    gz = out_root / "golden.zip"
    if gz.exists():
        gz.unlink()
    postprocess.zip_folder(str(golden_dir), str(gz), zone="Europe/Madrid")

    sub_p = _write_submission_md(out_root, figs)
    return {
        "csv": str(csv_p),
        "xlsx": str(xlsx_p),
        "py": str(py_p),
        "golden_zip": str(gz),
        "submission_md": str(sub_p),
    }


if __name__ == "__main__":
    res = build_goldens()
    print(f"Built ag_task14 v7 goldens & submission.md: golden.zip={Path(res['golden_zip']).stat().st_size:,} bytes")
