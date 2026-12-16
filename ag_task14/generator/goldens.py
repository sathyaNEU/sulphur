#!/usr/bin/env python3
"""
ag_task14 v10 -- Golden Deliverables, golden.zip, and submission.md Generator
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
import math as _m
import os
import re
import shutil
import sys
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
        "trend_cycle_corr_rho", "pop_cycle_sd_eur_mwh", "jv_hr_mw2", "iv_hr_mw2",
        "beta_dr_kw_per_kwh", "feeder_bind_rate",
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
            "trend_cycle_corr_rho": f"{s1['rho']:.6f}",
            "pop_cycle_sd_eur_mwh": f"{s1['sig_c']:.6f}",
            "jv_hr_mw2": f"{s2['jv_hr']:.6f}",
            "iv_hr_mw2": f"{s2['iv_hr']:.6f}",
            "beta_dr_kw_per_kwh": f"{s3['beta_dr_kw_per_kwh']:.6f}",
            "feeder_bind_rate": f"{s3['feeder_bind_rate']:.6f}",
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
    q4a = s2["q4_acceptance_audit"]
    ba1 = s1["bic_audit"]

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
        f"(Expected Cost EUR {d['min_annual_cost_eur_m']:.4f} million/yr; saves EUR {d['cost_margin_eur_m']:.4f} million/yr vs {d['runner_up_code']})"
    )
    ws0["A4"].font = f_banner
    ws0["A4"].fill = sel_fill

    _hdr_row(ws0, 6, ["Executive Certification KPI", "Symbol / Basis", "Certified Value", "Units / Band", "Audit Source"])
    kpi_rows = [
        ("Selected 2028/29 FCR Reserve Block", "Discrete argmin C(R)", "=INDEX('05_Cost_Curve'!A6:A12,MATCH(MIN('05_Cost_Curve'!G6:G12),'05_Cost_Curve'!G6:G12,0))", "10 MW REE FCR block", "05_Cost_Curve", "@"),
        ("Accredited VPP Firm Capacity Tier", "10 MW inclusive lower", "='04_VPP_Short_Side'!C9", "10 MW VPP tranche", "04_VPP_Short_Side", "@"),
        ("Merchant Opportunity Shadow Band", "LOW / MID / HIGH", "='02_UC_UR_OppCost'!C11", "Schedule Sec. 2.1", "02_UC_UR_OppCost", "@"),
        ("Minimum Annual Net Reserve Cost", "C(FCR_50MW)", "=MIN('05_Cost_Curve'!G6:G12)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Runner-Up Reserve Block", "2nd lowest C(R)", "=INDEX('05_Cost_Curve'!A6:A12,MATCH(SMALL('05_Cost_Curve'!G6:G12,2),'05_Cost_Curve'!G6:G12,0))", "Next-best discrete block", "05_Cost_Curve", "@"),
        ("Runner-Up Annual Net Reserve Cost", "C(Runner-Up)", "=SMALL('05_Cost_Curve'!G6:G12,2)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Annual Cost Savings vs Runner-Up", "C(Runner-Up) - C(Win)", "=C12-C10", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Continuous Cost-Minimizing Reserve", "R*_cont", "='05_Cost_Curve'!C16", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Required BESS Lock-Up at 50 MW", "R_bess(50) = max(0,50-R_vpp)", "=INDEX('05_Cost_Curve'!C6:C12,MATCH(C7,'05_Cost_Curve'!A6:A12,0))", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Step 1: Merchant Opportunity Shadow Rate", "c_opp = 250.0 * sigma_c", "='02_UC_UR_OppCost'!C10", "EUR k/MW-yr", "02_UC_UR_OppCost", "#,##0.000"),
        ("Step 2: Actuarial Contingency Jump Scale", "sigma_jump = sqrt(JV_ann/18500)", "='03_ACE_Deconvolution'!C10", "MW", "03_ACE_Deconvolution", "#,##0.000"),
        ("Step 3: Distributed VPP Firm Accreditation", "R_vpp = 105.0 * beta_DR", "='04_VPP_Short_Side'!C8", "MW", "04_VPP_Short_Side", "#,##0.000"),
        ("FCR_50MW sigma_jump Safety Headroom", "min(to FCR_40, to FCR_60)", "=MIN('05_Cost_Curve'!C22,'05_Cost_Curve'!C23)", "MW to nearest block switch", "05_Cost_Curve", "#,##0.00"),
        ("Workbook Audit Reconciliation Status", "15 live formula checks", "='07_Audit_Checks'!C22", "ALL PASS required", "07_Audit_Checks", "@"),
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

    ws0["A23"] = "2028/29 Discrete 10 MW Fast-Reserve Cost Curve Summary (Linked to 05_Cost_Curve)"
    ws0["A23"].font = f_h2
    _hdr_row(ws0, 24, ["Block Code", "Reserve (MW)", "BESS Lock-Up (MW)", "Total Cost (EUR M/yr)", "Delta vs Winner (EUR M/yr)"])
    for i, row_c in enumerate(figs["cost_curve"]):
        r0 = 25 + i
        rs = 6 + i
        ws0.cell(r0, 1, f"='05_Cost_Curve'!A{rs}").font = f_lbl
        ws0.cell(r0, 2, f"='05_Cost_Curve'!B{rs}").number_format = "#,##0"
        ws0.cell(r0, 3, f"='05_Cost_Curve'!C{rs}").number_format = "#,##0.000"
        ws0.cell(r0, 4, f"='05_Cost_Curve'!G{rs}").number_format = "#,##0.0000"
        ws0.cell(r0, 5, f"='05_Cost_Curve'!I{rs}").number_format = "#,##0.0000"
        is_win = bool(row_c["selected"])
        for ci in range(1, 6):
            cell = ws0.cell(r0, ci)
            if ci > 1:
                cell.font = f_lbl if is_win else f_val
                cell.alignment = Alignment(horizontal="right")
            cell.border = bdr
            if is_win:
                cell.fill = sel_fill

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
    _set_widths(ws0, {1: 42, 2: 30, 3: 18, 4: 24, 5: 22})

    # =========================================================================
    # Sheet 1: 01_Schedule_Inputs
    # =========================================================================
    ws1 = wb.create_sheet("01_Schedule_Inputs")
    ws1["A1"] = "Schedule IR-BAL-2028 Filed Contractual Constants and Band Boundaries"
    ws1["A1"].font = f_title
    _hdr_row(ws1, 4, ["Contract Parameter", "Symbol", "Filed Value", "Units", "Schedule Reference"])
    inp_rows = [
        ("Merchant opportunity shadow multiplier", "OPP_SHADOW_MULT", c["S1_OPP_MULT"], "EUR k/MW-yr per sigma_c", "Sec. 2.1", "0.00"),
        ("15-minute calendar telemetry intervals", "TICKS_15M_YR", c["S1_N_TICKS"], "intervals", "Sec. 2.1", "#,##0"),
        ("Sampling step duration", "DT_15M_HR", c["S1_DT_HR"], "hours / interval", "Sec. 2.1", "0.00"),
        ("Total calendar operating hours", "HRS_YR", "=C6*C7", "hours", "Sec. 2.1", "#,##0.0"),
        ("REE 10-minute calendar intervals", "TICKS_10M_YR", c["S2_N_TICKS"], "intervals", "Sec. 2.2", "#,##0"),
        ("Calendar year hours", "ACE_HRS_YR", c["S2_TOTAL_HRS"], "hours", "Sec. 2.2", "#,##0.0"),
        ("Actuarial jump-scale divisor", "ACE_JUMP_DIVISOR", c["S2_JUMP_DIVISOR"], "MW^2 / MW^2", "Sec. 2.2", "#,##0.0"),
        ("Installed VPP fleet storage capacity", "VPP_FLEET_MWH", c["S3_Q_VPP_MWH"], "MWh", "Sec. 2.3", "#,##0.0"),
        ("Convex BESS lock-up congestion slope", "KAPPA_CONG", c["KAPPA_CONG"], "EUR k/(MW^2 * yr)", "Sec. 3.1", "0.00"),
        ("Unserved contingency event penalty", "P_PEN", c["P_PEN_EURK_MW"], "EUR k/(MW * event)", "Sec. 3.1", "0.00"),
        ("Annual actuarial contingency windows", "N_YR", c["S2_N_ACTUARIAL_YR"], "windows/yr", "Sec. 3.1", "#,##0"),
        ("Annual penalty coefficient (P_pen * N_yr)", "PEN_ANNUAL_COEF", "=C14*C15", "EUR k/(MW * yr)", "Sec. 3.1", "#,##0.0"),
        ("Conformed DSO peak-shaving activations", "DR_EVENTS_YR", c["S3_N_EVENTS"], "events (480 units / 48 subs)", "Sec. 2.3", "#,##0"),
        ("Merchant opp band LOW/MID cutoff", "OPP_LOW_CUT", c["OPP_BAND_LOW"], "EUR k/MW-yr", "Sec. 2.1", "#,##0.0"),
        ("Merchant opp band MID/HIGH cutoff", "OPP_HIGH_CUT", c["OPP_BAND_HIGH"], "EUR k/MW-yr", "Sec. 2.1", "#,##0.0"),
        ("VPP_20MW lower bound (inclusive)", "VPP_20_LO", 15.0, "MW", "Sec. 2.3", "0.0"),
        ("VPP_30MW lower bound (inclusive)", "VPP_30_LO", 25.0, "MW", "Sec. 2.3", "0.0"),
        ("VPP_40MW lower bound (inclusive)", "VPP_40_LO", 35.0, "MW", "Sec. 2.3", "0.0"),
        ("VPP_50MW lower bound (inclusive)", "VPP_50_LO", 45.0, "MW", "Sec. 2.3", "0.0"),
        ("Maximum discrete trip interval share", "MAX_TRIP_SHARE", c["S2_MAX_JUMP_RATE"], "share of 10-min intervals", "Sec. 2.2", "0.00%"),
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
    # Sheet 2: 02_UC_UR_OppCost (Step 1 -- Correlated Unobserved-Components UC-UR)
    # =========================================================================
    ws2 = wb.create_sheet("02_UC_UR_OppCost")
    ws2["A1"] = "Step 1: Correlated Trend-Cycle Decomposition (UC-UR) and Intraday Arbitrage Opportunity Cost"
    ws2["A1"].font = f_title
    _hdr_row(ws2, 4, ["Step 1 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s1_rows = [
        ("AR(2) Intraday Arbitrage Cycle Lag-1 Coef (phi_1)", "Joint UC-UR-X Predictive MLE (35,040 ticks)", s1["phi1"], "dimensionless", "Stationary cycle persistence", "0.000000"),
        ("AR(2) Intraday Arbitrage Cycle Lag-2 Coef (phi_2)", "Joint UC-UR-X Predictive MLE (35,040 ticks)", s1["phi2"], "dimensionless", "Cycle oscillation damping", "0.000000"),
        ("Intraday Arbitrage Cycle Innovation SD (sigma_eps)", "Joint UC-UR-X Predictive MLE (35,040 ticks)", s1["sig_eps"], "EUR/MWh", "Cycle shock scale", "0.000000"),
        ("Permanent-Transitory Innovation Correlation (rho)", "Corr(eta_t, eps_t) via Joint UC-UR-X MLE", s1["rho"], "correlation", "Storage shock-absorption buffering", "0.000000"),
        ("Stationary Population Cycle SD (sigma_c)", "sqrt((1-phi_2)*sigma_eps^2 / ((1+phi_2)*((1-phi_2)^2-phi_1^2)))", "=SQRT((1-C6)*(C7^2)/((1+C6)*((1-C6)^2-C5^2)))", "EUR/MWh", "Unconditional population SD of c(t)", "0.000000"),
        ("Annualized Merchant Opportunity Shadow Rate (c_opp)", "250.00 * sigma_c", "='01_Schedule_Inputs'!C5*C9", "EUR k/MW-yr", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Merchant Opportunity Shadow Band", "Live band formula", "=IF(C10<'01_Schedule_Inputs'!C18,\"LOW\",IF(C10>='01_Schedule_Inputs'!C19,\"HIGH\",\"MID\"))", "LOW / MID / HIGH", "Certified band = MID", "@"),
        ("Innovation Whiteness Ljung-Box(24) p-Value", "Predictive innovations of dP | dW (df=24)", s1["lb24_p"], "p-value", "Acceptance rule: LB24 p >= 0.05", "0.0000"),
        ("Schedule Sec. 2.1 Whiteness Validation", "Live LB24 validation formula", "=IF(C12>=0.05,\"PASS\",\"FAIL\")", "PASS / FAIL", "Minimum BIC + white innovations", "@"),
    ]
    for r_i, (nm, desc, val, unit, note, nfmt) in enumerate(s1_rows, 5):
        ws2.cell(r_i, 1, nm).font = f_lbl
        ws2.cell(r_i, 2, desc).font = f_val
        c3 = ws2.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_lbl if r_i in (9, 10, 11, 13) else (f_val if is_f else f_inp)
        c3.fill = sel_fill if r_i in (10, 11, 13) else (calc_fill if is_f else input_fill)
        c3.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        c3.number_format = nfmt
        ws2.cell(r_i, 4, unit).font = f_val
        ws2.cell(r_i, 5, note).font = f_note
        for ci in range(1, 6):
            ws2.cell(r_i, ci).border = bdr

    ws2["A15"] = "Valid Correlated UC-UR Estimator Family (6 Estimators) vs Rejected Orthogonal UC-0 / Filtered / Ad-Hoc Routes"
    ws2["A15"].font = f_h2
    _hdr_row(ws2, 16, ["Estimator / Approach", "Category", "sigma_c (EUR/MWh)", "c_opp (EUR k/MW-yr)", "Band", "% vs Golden c_opp"])
    s1_comp = [
        ("Joint Correlated UC-UR-X Predictive MLE (Golden)", "Valid", s1["valid_variants"]["golden"]["sig_c"]),
        ("Unrestricted ARIMAX(2,1,2) MLE + MNZ Inversion", "Valid", s1["valid_variants"]["v_arimax212_mnz"]["sig_c"]),
        ("Two-Step Diff-OLS + Correlated UC-UR MLE", "Valid", s1["valid_variants"]["v_diff_ols_ucur"]["sig_c"]),
        ("Frequency-Domain Whittle Spectral UC-UR MLE", "Valid", s1["valid_variants"]["v_whittle_ucur"]["sig_c"]),
        ("Correlated UC-UR AR(3) Spectral MLE", "Valid", s1["valid_variants"]["v_ucur_ar3"]["sig_c"]),
        ("Split-Half Pooled Correlated UC-UR MLE", "Valid", s1["valid_variants"]["v_split_ucur"]["sig_c"]),
        ("Exact Diffuse Kalman RTS Posterior RMS Check", "Valid (Check)", s1["kalman_rts_check"]["rts_post_rms"]),
        ("Orthogonal UC-0 AR(2) Default (rho = 0)", "Rejected (BIC/LB24)", s1["wrong_triages"]["uc0_ar2"]["sig_c"]),
        ("Orthogonal UC-0 AR(2) + Measurement Noise", "Rejected (BIC)", s1["wrong_triages"]["uc0_ar2_meas"]["sig_c"]),
        ("Orthogonal UC-0 AR(4) Cycle", "Rejected (BIC)", s1["wrong_triages"]["uc0_ar4"]["sig_c"]),
        ("Orthogonal UC-0 ARMA(2,1) Cycle", "Rejected (BIC)", s1["wrong_triages"]["uc0_arma21"]["sig_c"]),
        ("Beveridge-Nelson Filtered Cycle SD(E[c_t|I_t])", "Rejected (Shrunk)", s1["wrong_triages"]["bn_filtered_sd"]["sig_c"]),
        ("15-Min First-Difference Residual SD", "Rejected (Diff)", s1["wrong_triages"]["diff15_resid_sd"]["sig_c"]),
        ("Legacy v2.4 Plain OLS Residual SD(P | W)", "Rejected (Nonstat.)", s1["wrong_triages"]["legacy_ols_resid_sd"]["sig_c"]),
        ("Hodrick-Prescott Filter (lambda = 1,600)", "Rejected (Non-LL)", s1["wrong_triages"]["hp_1600"]["sig_c"]),
        ("Hamilton Regression Filter (h = 24, p = 4)", "Rejected (Non-LL)", s1["wrong_triages"]["hamilton_24_4"]["sig_c"]),
    ]
    for idx, (nm, cat, sc_v) in enumerate(s1_comp, 17):
        ws2.cell(idx, 1, nm).font = f_lbl if idx == 17 else f_val
        ws2.cell(idx, 2, cat).font = f_val
        c3 = ws2.cell(idx, 3, sc_v)
        c3.font = f_inp
        c3.number_format = "0.000000"
        c4 = ws2.cell(idx, 4, f"=C{idx}*'01_Schedule_Inputs'!$C$5")
        c4.font = f_val
        c4.number_format = "#,##0.0000"
        c5 = ws2.cell(idx, 5, f"=IF(D{idx}<'01_Schedule_Inputs'!$C$18,\"LOW\",IF(D{idx}>='01_Schedule_Inputs'!$C$19,\"HIGH\",\"MID\"))")
        c5.alignment = Alignment(horizontal="center")
        c5.font = f_val
        c6 = ws2.cell(idx, 6, f"=(D{idx}-$C$10)/$C$10")
        c6.number_format = "+0.0%;-0.0%;0.0%"
        c6.font = f_val
        fill = sel_fill if idx == 17 else (warn_fill if "Rejected" in cat else calc_fill)
        for ci in range(1, 7):
            ws2.cell(idx, ci).border = bdr
            if ci >= 4:
                ws2.cell(idx, ci).fill = fill

    ws2["A34"] = "Schedule Sec. 2.1 Predictive BIC and Ljung-Box(24) Model Selection Audit (Minimum BIC + LB24 p >= 0.05)"
    ws2["A34"].font = f_h2
    _hdr_row(ws2, 35, ["Candidate Specification", "Category", "Delta BIC vs Min", "LB24 p-Value", "Sec. 2.1 Gate", "Implied Band"])
    s1_bic_rows = [
        ("Joint Correlated UC-UR-X AR(2) MLE (Golden)", "Valid (Min BIC)", 0.0, ba1["uc_ur_ar2_joint"]["lb24_p"], True, "MID"),
        ("Unrestricted ARIMAX(2,1,2) + MNZ Bijection", "Valid (Equivalent)", ba1["arimax212_mnz"]["dbic"], ba1["arimax212_mnz"]["lb24_p"], True, "MID"),
        ("Two-Step Diff-OLS + UC-UR AR(2)", "Valid (Near-Identical)", ba1["diff_ols_ucur"]["dbic"], ba1["diff_ols_ucur"]["lb24_p"], True, "MID"),
        ("Correlated UC-UR AR(3) (Overparameterized)", "Penalized (+BIC)", ba1["uc_ur_ar3_whittle"]["dbic"], None, False, "MID"),
        ("Orthogonal UC-0 AR(2) (rho = 0)", "Rejected (Spectral)", ba1["uc0_ar2"]["dbic"], ba1["uc0_ar2"]["lb24_p"], False, "HIGH"),
        ("Orthogonal UC-0 AR(2) + Measurement Noise", "Rejected (Spectral)", ba1["uc0_ar2_meas"]["dbic"], None, False, "HIGH"),
        ("Orthogonal UC-0 AR(4)", "Rejected (Spectral)", ba1["uc0_ar4"]["dbic"], None, False, "HIGH"),
        ("Orthogonal UC-0 ARMA(2,1)", "Rejected (Spectral)", ba1["uc0_arma21"]["dbic"], None, False, "HIGH"),
        ("Under-Specified AR(1) Cycle (ARMAX(1,1,1))", "Rejected (LB24/BIC)", ba1["ar1_cycle_armax111"]["dbic_vs_gold"], ba1["ar1_cycle_armax111"]["lb_p"], False, "N/A"),
        ("Level-OLS beta_W + UC-UR (Spurious Drift)", "Rejected (+4,181 BIC)", ba1["level_ols_ucur"]["dbic"], ba1["level_ols_ucur"]["lb24_p"], False, "MID"),
    ]
    for r_i, (nm, cat, db_v, pv_v, is_ok, bnd) in enumerate(s1_bic_rows, 36):
        ws2.cell(r_i, 1, nm).font = f_lbl if r_i == 36 else f_val
        ws2.cell(r_i, 2, cat).font = f_val
        ws2.cell(r_i, 3, db_v).number_format = "+#,##0.00;-#,##0.00;0.00"
        ws2.cell(r_i, 3).font = f_inp
        if pv_v is not None:
            ws2.cell(r_i, 4, pv_v).number_format = "0.0000"
            ws2.cell(r_i, 4).font = f_inp
        else:
            ws2.cell(r_i, 4, "-").alignment = Alignment(horizontal="center")
            ws2.cell(r_i, 4).font = f_note
        c5 = ws2.cell(
            r_i,
            5,
            f"=IF(AND(C{r_i}<=1,IF(ISNUMBER(D{r_i}),D{r_i}>=0.05,TRUE)),\"ACCEPT\",\"REJECT\")",
        )
        c5.alignment = Alignment(horizontal="center")
        c5.font = f_lbl
        c5.fill = sel_fill if is_ok else warn_fill
        c6 = ws2.cell(r_i, 6, bnd)
        c6.alignment = Alignment(horizontal="center")
        c6.font = f_val
        for ci in range(1, 7):
            ws2.cell(r_i, ci).border = bdr
    _set_widths(ws2, {1: 48, 2: 24, 3: 20, 4: 20, 5: 16, 6: 18})

    # =========================================================================
    # Sheet 3: 03_ACE_Deconvolution (Step 2 -- Q4-Calibrated HMM-SVJ & LOO SVJ-EM)
    # =========================================================================
    ws3 = wb.create_sheet("03_ACE_Deconvolution")
    ws3["A1"] = "Step 2: REE 10-Minute ACE Smooth Synoptic Volatility and Submerged-Jump Deconvolution (Q4 + Sparsity Calibrated)"
    ws3["A1"].font = f_title
    _hdr_row(ws3, 4, ["Step 2 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    q4_gold = q4a["hmm_k21_rviv"]
    s2_rows = [
        ("Annual Realized Total ACE Variation (RV_ann)", "Sum(ace_delta_mw^2) over 52,560 ticks", s2["rv_ann"], "MW^2 / yr", "Exact conformed control sum", "#,##0.00"),
        ("Annual Discrete Jump Variation (JV_ann)", "RV_ann - IV_ann (exact additive)", "=C5-C7", "MW^2 / yr", "Deconvolved contingency trips", "#,##0.00"),
        ("Annual Continuous Ramp Variation (IV_ann)", "Kitagawa HMM-SVJ K=21", s2["iv_ann"], "MW^2 / yr", "Continuous 30h synoptic diffusion", "#,##0.00"),
        ("Hourly Jump Variation Rate (JV_hr)", "JV_ann / 8,760", "=C6/'01_Schedule_Inputs'!C10", "MW^2 / hr", "Schedule Sec. 2.2", "#,##0.0000"),
        ("Hourly Continuous Ramp Variation Rate (IV_hr)", "IV_ann / 8,760", "=C7/'01_Schedule_Inputs'!C10", "MW^2 / hr", "Schedule Sec. 2.2", "#,##0.0000"),
        ("Actuarial Contingency Risk Scale (sigma_jump)", "sqrt(JV_ann / 18,500)", "=SQRT(C6/'01_Schedule_Inputs'!C11)", "MW", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Jump Variance Share of Total ACE Variation", "JV_ann / RV_ann", "=C6/C5", "share", "Discrete contingency share of RV", "0.00%"),
        ("Held-Out Q4 2027 Continuous PIT Jarque-Bera p-Value", "Causal Q1-Q3 fit -> 1h-ahead Q4 PIT", q4_gold["jb_p"], "p-value", "Acceptance rule: JB p >= 0.05", "0.0000"),
        ("Held-Out Q4 2027 Business Acceptance Status", "Live 5-part Q4 + sparsity + tail rule", "=IF(AND(C12>=0.05,ABS(C14)<=0.15,C15>=0.94,C15<=1.06,C16>=0.0015,C17<='01_Schedule_Inputs'!C24),\"PASS\",\"FAIL\")", "PASS / FAIL", "Required by Schedule Sec. 2.2", "@"),
        ("Held-Out Q4 2027 Continuous Excess Kurtosis", "Acceptance rule: abs(kurt) <= 0.15", q4_gold["kurt"], "excess kurtosis", "Measures residual jump leakage", "0.0000"),
        ("Held-Out Q4 2027 Continuous Standardized Variance", "Acceptance rule: [0.94, 1.06]", q4_gold["var"], "variance", "Unit-variance diffusion check", "0.0000"),
        ("Held-Out Q4 2027 3-Sigma Tail Share P(|z| > 3.0)", "Acceptance rule: >= 0.15% (N(0,1)=0.270%)", q4_gold["tail3"], "tail share", "Untruncated Gaussian tail check", "0.000%"),
        ("Annual Discrete Trip Interval Share (p_jump)", "Acceptance rule: p_jump <= 15.0%", s2["hmm_params"]["p_jump"], "share", "Sparse contingency trip regime", "0.00%"),
    ]
    for r_i, (nm, desc, val, unit, note, nfmt) in enumerate(s2_rows, 5):
        ws3.cell(r_i, 1, nm).font = f_lbl
        ws3.cell(r_i, 2, desc).font = f_val
        c3 = ws3.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_lbl if r_i in (10, 13) else (f_val if is_f else f_inp)
        c3.fill = sel_fill if r_i in (10, 13) else (calc_fill if is_f else input_fill)
        c3.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        c3.number_format = nfmt
        ws3.cell(r_i, 4, unit).font = f_val
        ws3.cell(r_i, 5, note).font = f_note
        for ci in range(1, 6):
            ws3.cell(r_i, ci).border = bdr

    ws3["A19"] = "Held-Out Q4 2027 Out-of-Observation Diffusion Calibration, 3-Sigma Tail, and <=15% Sparsity Audit (All Passing Routes Hold FCR_50MW)"
    ws3["A19"].font = f_h2
    _hdr_row(ws3, 20, [
        "Estimator / Approach", "Category", "sigma_jump (MW)", "Block (Alone)",
        "Trip Share", "Q4 Var", "Q4 Kurt", "Q4 JB p", "Q4 P(|z|>3)", "Q4 Gate", "% vs Golden",
    ])
    s2_q4_order = [
        ("hmm_k21_rviv", "Kitagawa HMM-SVJ K=21 (RV - IV, Golden)", "Valid (Core)"),
        ("hmm_k17_rviv", "Kitagawa HMM-SVJ K=17 (RV - IV)", "Valid (Core)"),
        ("hmm_k25_rviv", "Kitagawa HMM-SVJ K=25 (RV - IV)", "Valid (Core)"),
        ("loo_unif16_rviv", "LOO Gaussian-Kernel SVJ-EM Unif bw=16", "Valid (Core)"),
        ("loo_oct24_rviv", "LOO Gaussian-Kernel SVJ-EM Octile bw=24", "Valid (Core)"),
        ("loo_unif24_rviv", "LOO Gaussian-Kernel SVJ-EM Unif bw=24", "Valid (Core)"),
        ("loo_unif12_rviv", "LOO Gaussian-Kernel SVJ-EM Unif bw=12", "Valid (Cross-Fam)"),
        ("hmm_merton_rviv", "Kitagawa HMM Merton-Scaled (<=15% Capped)", "Valid (Cross-Fam)"),
        ("hourly_loggarch_bimodal_sp15", "Hourly Log-GARCH(1,1)-Bimodal (<=15%)", "Valid (Cross-Fam)"),
        ("raw_garch_merton_uncon", "Unconstrained Raw GARCH(1,1)-Merton", "Rejected (>15% Trips)"),
        ("raw_garch_merton_sp15", "Sparse-Capped Raw GARCH(1,1)-Merton (<=15%)", "Rejected (Q4 Fail)"),
        ("bipower_variation", "Bipower Variation (BNS 2004)", "Rejected (Multipower)"),
        ("medrv", "MedRV (3-Tick Median Multipower)", "Rejected (Multipower)"),
        ("minrv", "MinRV (2-Tick Minimum Multipower)", "Rejected (Multipower)"),
        ("tripower", "Tripower Variation (TPV)", "Rejected (Multipower)"),
        ("mad25_4sigma", "25-Tick (+/-12) MAD 4.0-Sigma Cut", "Rejected (Threshold)"),
        ("local_bv_4.0s", "Local-BV 4.0-Sigma Threshold", "Rejected (Threshold)"),
        ("local_bv_3.5s", "Local-BV 3.5-Sigma Threshold", "Rejected (Threshold)"),
        ("local_bv_3.0s", "Local-BV 3.0-Sigma Threshold", "Rejected (Threshold)"),
        ("mancini_loo12_c285", "Calibrated Mancini LOO-Gauss 2.85-Sigma Thr", "Rejected (Tail Cut)"),
        ("static_3sd", "Legacy v2.4 Static 3.5*SD Alarm", "Rejected (Static)"),
        ("global_gmm2", "Global 2-Component Zero-Mean GMM", "Rejected (Conflated)"),
    ]
    for idx, (key, nm, cat) in enumerate(s2_q4_order, 21):
        qv = q4a[key]
        ws3.cell(idx, 1, nm).font = f_lbl if idx == 21 else f_val
        ws3.cell(idx, 2, cat).font = f_val
        ws3.cell(idx, 3, qv["sig_jump_mw"]).number_format = "#,##0.0000"
        ws3.cell(idx, 3).font = f_inp
        c4 = ws3.cell(idx, 4, qv["alone_fcr_block"])
        c4.alignment = Alignment(horizontal="center")
        c4.font = f_lbl if qv["passed"] else f_val
        if qv["p_jump"] is not None:
            ws3.cell(idx, 5, qv["p_jump"]).number_format = "0.00%"
            ws3.cell(idx, 5).font = f_inp
        else:
            ws3.cell(idx, 5, "-").alignment = Alignment(horizontal="center")
            ws3.cell(idx, 5).font = f_note
        ws3.cell(idx, 6, qv["var"]).number_format = "0.0000"
        ws3.cell(idx, 6).font = f_inp
        ws3.cell(idx, 7, qv["kurt"]).number_format = "+0.0000;-0.0000;0.0000"
        ws3.cell(idx, 7).font = f_inp
        ws3.cell(idx, 8, qv["jb_p"]).number_format = "0.0000"
        ws3.cell(idx, 8).font = f_inp
        ws3.cell(idx, 9, qv["tail3"]).number_format = "0.000%"
        ws3.cell(idx, 9).font = f_inp
        c10 = ws3.cell(
            idx,
            10,
            f"=IF(AND(IF(ISNUMBER(E{idx}),E{idx}<='01_Schedule_Inputs'!$C$24,TRUE),H{idx}>=0.05,ABS(G{idx})<=0.15,F{idx}>=0.94,F{idx}<=1.06,I{idx}>=0.0015),\"PASS\",\"FAIL\")",
        )
        c10.alignment = Alignment(horizontal="center")
        c10.font = f_lbl
        c11 = ws3.cell(idx, 11, f"=(C{idx}-$C$10)/$C$10")
        c11.number_format = "+0.0%;-0.0%;0.0%"
        c11.font = f_val
        fill = sel_fill if idx == 21 else (calc_fill if qv["passed"] else warn_fill)
        for ci in range(1, 12):
            ws3.cell(idx, ci).border = bdr
            if ci in (4, 10, 11):
                ws3.cell(idx, ci).fill = fill
    _set_widths(ws3, {1: 44, 2: 22, 3: 16, 4: 14, 5: 12, 6: 11, 7: 12, 8: 11, 9: 11, 10: 11, 11: 14})

    # =========================================================================
    # Sheet 4: 04_VPP_Short_Side (Step 3 -- Maddala-Nelson Short-Side MLE)
    # =========================================================================
    ws4 = wb.create_sheet("04_VPP_Short_Side")
    ws4["A1"] = "Step 3: Stochastic Feeder-Curtailed Short-Side VPP Firm Yield (Maddala-Nelson MLE)"
    ws4["A1"].font = f_title
    _hdr_row(ws4, 4, ["Step 3 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    nk = s3["wrong_triages"]["det_kink_nlls"]
    irw = s3["wrong_triages"]["irw_nlls_25bin"]
    s3_rows = [
        ("Structural Marginal Peak-Shaving Slope (beta_DR)", "Exact Maddala-Nelson Normal Short-Side MLE", s3["beta_dr_kw_per_kwh"], "kW / kWh", "4,800 events across 480 units / 48 subs", "0.000000"),
        ("Implied Feeder Thermal Curtailment Share", "Mean P(Y_grid < Y_VPP | Y_obs)", s3["feeder_bind_rate"], "binding share", "Fraction of events capped by feeder headroom", "0.00%"),
        ("Unconstrained VPP Dispatch Share", "1 - feeder_bind_rate", "=1-C6", "unconstrained share", "Events operating on true battery branch", "0.00%"),
        ("Accredited Distributed VPP Firm Capacity (R_vpp)", "105.0 MWh * beta_DR", "='01_Schedule_Inputs'!C12*C5", "MW", "Feeds Sec. 3.1 R_bess(R)", "#,##0.0000"),
        ("VPP Firm Accreditation Tier", "Live 10 MW lower-bound formula", "=IF(C8<'01_Schedule_Inputs'!C20,\"VPP_10MW\",IF(C8<'01_Schedule_Inputs'!C21,\"VPP_20MW\",IF(C8<'01_Schedule_Inputs'!C22,\"VPP_30MW\",IF(C8<'01_Schedule_Inputs'!C23,\"VPP_40MW\",\"VPP_50MW\"))))", "10 MW tier", "Certified tier = VPP_30MW", "@"),
        ("BIC Dominance vs Quadratic Interaction (Poly2)", "BIC(Poly2) - BIC(MN)", s3["dbic_vs_poly2"], "Delta BIC", "Decisive likelihood advantage", "+#,##0.00"),
        ("BIC Dominance vs Stochastic Frontier (SFA)", "BIC(SFA) - BIC(MN)", s3["dbic_vs_sfa"], "Delta BIC", "Rules out one-sided inefficiency SFA", "+#,##0.00"),
        ("BIC Dominance vs Deterministic-Kink NLLS", "BIC(Det-Kink NLLS) - BIC(MN)", nk["dbic_vs_mn"], "Delta BIC", "Rules out additive-error min() NLLS", "+#,##0.00"),
        ("Crossing-Region Residual t-Stat (|mS-mD|<=3 kW)", "Unbiased crossing check vs Det-Kink (-4.63) / IRW (-4.57)", s3["cross_t_mn"], "t-statistic", "Schedule Sec. 2.3 unbiasedness gate (|t|<2)", "+0.00;-0.00;0.00"),
        ("Minimum Observed Metered Peak-Shaving Export", "min(peak_shave_kw)", s3["y_obs_min_kw"], "kW", "Strictly positive; zero constant cap or pile-up", "0.0000"),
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

    ws4["A16"] = "Valid Maddala-Nelson Short-Side Family (6 Estimators) vs Rejected Regression / Quantile / SFA / MoE / NLLS Routes"
    ws4["A16"].font = f_h2
    _hdr_row(ws4, 17, ["Estimator / Approach", "Category", "beta_DR (kW/kWh)", "R_vpp (MW)", "VPP Tier", "% vs Golden"])
    s3_comp = [
        ("Exact Maddala-Nelson Normal Short-Side MLE (Golden)", "Valid", s3["valid_variants"]["golden"]["beta_dr"]),
        ("Exact Truncated-Normal Short-Side EM", "Valid", s3["valid_variants"]["v_mn_em"]["beta_dr"]),
        ("Student-t (df=15) Short-Side MLE", "Valid", s3["valid_variants"]["v_mn_t15"]["beta_dr"]),
        ("Logistic-Error Short-Side MLE", "Valid", s3["valid_variants"]["v_mn_logistic"]["beta_dr"]),
        ("Correlated Bivariate-Normal Short-Side MLE", "Valid", s3["valid_variants"]["v_mn_bvn"]["beta_dr"]),
        ("4-Corridor Stratified Maddala-Nelson MLE", "Valid", s3["valid_variants"]["v_mn_strat4"]["beta_dr"]),
        ("Legacy v2.4 Pooled Univariate OLS", "Rejected (Curtailment)", s3["wrong_triages"]["legacy_uni_ols"]["beta_dr"]),
        ("Multiple OLS (Controlling Load and Temp)", "Rejected (Curtailment)", s3["wrong_triages"]["multiple_ols"]["beta_dr"]),
        ("Top-15% Low-Load Headroom Slice OLS", "Rejected (Selection)", s3["wrong_triages"]["top15_headroom_ols"]["beta_dr"]),
        ("Quadratic Interaction Poly2 @ p05 Load", "Rejected (Atten.)", s3["wrong_triages"]["poly2_p05"]["beta_dr"]),
        ("Quadratic Interaction Poly2 @ Min Load", "Rejected (Atten.)", s3["wrong_triages"]["poly2_min"]["beta_dr"]),
        ("Quantile Regression (tau = 0.95)", "Rejected (Slope Cap)", s3["wrong_triages"]["quantreg_95"]["beta_dr"]),
        ("Standard Stochastic Frontier (SFA)", "Rejected (Wrong DGP)", s3["wrong_triages"]["std_sfa"]["beta_dr"]),
        ("Ordinary 2-Component Mixture of Experts", "Rejected (No min-Order)", s3["wrong_triages"]["ord_2comp_moe"]["beta_dr"]),
        ("Deterministic-Kink Additive-Error NLLS", "Rejected (Jensen Bias)", nk["beta_dr"]),
        ("25-Bin Heteroscedastic IRW-NLLS", "Rejected (Jensen Bias)", irw["beta_dr"]),
        ("Naive Average Yield Ratio mean(Y/X)", "Rejected (Intercept)", s3["wrong_triages"]["naive_avg_ratio"]["beta_dr"]),
    ]
    for idx, (nm, cat, b_val) in enumerate(s3_comp, 18):
        ws4.cell(idx, 1, nm).font = f_lbl if idx == 18 else f_val
        ws4.cell(idx, 2, cat).font = f_val
        ws4.cell(idx, 3, b_val).number_format = "0.000000"
        ws4.cell(idx, 3).font = f_inp
        ws4.cell(idx, 4, f"=C{idx}*'01_Schedule_Inputs'!$C$12").number_format = "#,##0.0000"
        ws4.cell(idx, 5, f"=IF(D{idx}<'01_Schedule_Inputs'!$C$20,\"VPP_10MW\",IF(D{idx}<'01_Schedule_Inputs'!$C$21,\"VPP_20MW\",IF(D{idx}<'01_Schedule_Inputs'!$C$22,\"VPP_30MW\",IF(D{idx}<'01_Schedule_Inputs'!$C$23,\"VPP_40MW\",\"VPP_50MW\"))))")
        ws4.cell(idx, 5).alignment = Alignment(horizontal="center")
        ws4.cell(idx, 6, f"=(D{idx}-$C$8)/$C$8").number_format = "+0.0%;-0.0%;0.0%"
        fill = sel_fill if idx == 18 else (warn_fill if "Rejected" in cat else calc_fill)
        for ci in range(1, 7):
            ws4.cell(idx, ci).border = bdr
            if ci >= 4:
                ws4.cell(idx, ci).font = f_val
                ws4.cell(idx, ci).fill = fill
    _set_widths(ws4, {1: 50, 2: 24, 3: 18, 4: 16, 5: 14, 6: 16})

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
        ws5.cell(idx, 3, f"=MAX(0,B{idx}-'04_VPP_Short_Side'!$C$8)").number_format = "#,##0.0000"
        ws5.cell(idx, 4, f"=('02_UC_UR_OppCost'!$C$10*C{idx})/1000").number_format = "#,##0.0000"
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

    ws5["A15"] = "Continuous Minimizer and Underwriting Decision Boundaries"
    ws5["A15"].font = f_h2
    rob_rows = [
        ("Continuous Cost-Minimizing Reserve (R*_cont, MW)", d["continuous_r_star_mw"], "#,##0.0000"),
        ("Continuous BESS Lock-Up (R*_cont - R_vpp, MW)", "=C16-'04_VPP_Short_Side'!C8", "#,##0.0000"),
        ("FCR_50MW Step 1 c_opp Floor vs FCR_60MW (EUR k/MW-yr)", s1["fcr50_to_60_copp_floor"], "#,##0.00"),
        ("FCR_50MW Step 1 c_opp Ceiling vs FCR_40MW (EUR k/MW-yr)", s1["fcr50_to_40_copp_ceil"], "#,##0.00"),
        ("FCR_50MW Step 2 sigma_jump Floor vs FCR_40MW (MW)", s2["fcr50_sig_jump_floor_mw"], "#,##0.00"),
        ("FCR_50MW Step 2 sigma_jump Ceiling vs FCR_60MW (MW)", s2["fcr50_sig_jump_ceil_mw"], "#,##0.00"),
        ("Headroom Above FCR_40MW sigma_jump Boundary (MW)", "='03_ACE_Deconvolution'!C10-C20", "#,##0.000"),
        ("Headroom Below FCR_60MW sigma_jump Boundary (MW)", "=C21-'03_ACE_Deconvolution'!C10", "#,##0.000"),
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
    _set_widths(ws5, {1: 50, 2: 15, 3: 18, 4: 17, 5: 20, 6: 22, 7: 22, 8: 10, 9: 22, 10: 14})

    # =========================================================================
    # Sheet 6: 06_Conformation_Audit (Layer-1 Reconciliation & Exclusions)
    # =========================================================================
    ws6 = wb.create_sheet("06_Conformation_Audit")
    ws6["A1"] = "Telemetry Conformation Reconciliation and Scope Exclusion Ledger (ETL v3.0.0)"
    ws6["A1"].font = f_title
    ws6["A2"] = f"Watermark Seal: {man['watermark_seal_id']} | Integrity Checks: {man['checks_passed']}/{man['checks_total']} PASS | Manifest SHA-256: {man['manifest_digest_sha256'][:24]}..."
    ws6["A2"].font = f_note
    _hdr_row(ws6, 4, [
        "Operational Stream", "Source File", "Raw Records", "Superseded Dups",
        "Quarantined", "Parent Rollups Pruned", "Unit Conversions", "DST Folds",
        "Conformed Records", "Balance Check",
    ])
    stream_order = ("wind_scada_15min", "mibel_imbalance_15min", "ree_ace_10min", "dso_substation_dr", "vpp_oem_registry")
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
        ("pyrenees_hydro_snowpack_2027.csv", "Pyrenees basin snowpack and inflow survey", "Hydrology reference outside balancing schedule (Sec. 1.1)"),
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
    # Sheet 7: 07_Audit_Checks (15 Live Formula Reconciliation Checks)
    # =========================================================================
    ws7 = wb.create_sheet("07_Audit_Checks")
    ws7["A1"] = "Automated Risk-Control Formula Reconciliation and Certification Checks"
    ws7["A1"].font = f_title
    _hdr_row(ws7, 4, ["Check ID", "Audit Rule", "Live Value", "Expected / Target", "Status"])
    audit_rows = [
        ("CHK-01", "Selected discrete block equals FCR_50MW", "='00_Reserve_Dial'!C7", "FCR_50MW", "=IF(C5=D5,\"PASS\",\"FAIL\")"),
        ("CHK-02", "VPP firm accreditation tier equals VPP_30MW", "='00_Reserve_Dial'!C8", "VPP_30MW", "=IF(C6=D6,\"PASS\",\"FAIL\")"),
        ("CHK-03", "Merchant opportunity shadow band equals MID", "='00_Reserve_Dial'!C9", "MID", "=IF(C7=D7,\"PASS\",\"FAIL\")"),
        ("CHK-04", "Step 1 c_opp identity: 250.0 * sigma_c", "='02_UC_UR_OppCost'!C10", "=250*'02_UC_UR_OppCost'!C9", "=IF(ABS(C8-D8)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-05", "Step 2 sigma_jump identity: sqrt(JV_ann / 18500)", "='03_ACE_Deconvolution'!C10", "=SQRT('03_ACE_Deconvolution'!C6/18500)", "=IF(ABS(C9-D9)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-06", "Step 3 R_vpp identity: 105.0 * beta_DR", "='04_VPP_Short_Side'!C8", "=105*'04_VPP_Short_Side'!C5", "=IF(ABS(C10-D10)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-07", "FCR_50MW cost matches MIN across all 7 blocks", "='05_Cost_Curve'!G9", "=MIN('05_Cost_Curve'!G6:G12)", "=IF(ABS(C11-D11)<0.000001,\"PASS\",\"FAIL\")"),
        ("CHK-08", "Runner-up margin exceeds EUR 0.40M/yr", "='00_Reserve_Dial'!C13", 0.40, "=IF(C12>D12,\"PASS\",\"FAIL\")"),
        ("CHK-09", "Continuous R* inside FCR_50MW band [45, 55)", "='05_Cost_Curve'!C16", 50.0, "=IF(AND(C13>=45,C13<55),\"PASS\",\"FAIL\")"),
        ("CHK-10", "Certified sigma_jump clears FCR_50MW bounds by > 4 MW", "='00_Reserve_Dial'!C19", 4.0, "=IF(C14>D14,\"PASS\",\"FAIL\")"),
        ("CHK-11", "All 5 conformed telemetry streams balance exactly", "='06_Conformation_Audit'!J10", "ALL OK", "=IF(C15=D15,\"PASS\",\"FAIL\")"),
        ("CHK-12", "REE 10-min ACE conformed count equals 52,560", "='06_Conformation_Audit'!I7", 52560, "=IF(C16=D16,\"PASS\",\"FAIL\")"),
        ("CHK-13", "Step 1 Sec. 2.1 LB24 whiteness gate passes", "='02_UC_UR_OppCost'!C13", "PASS", "=IF(C17=D17,\"PASS\",\"FAIL\")"),
        ("CHK-14", "Step 2 held-out Q4 + <=15% sparsity gate passes", "='03_ACE_Deconvolution'!C13", "PASS", "=IF(C18=D18,\"PASS\",\"FAIL\")"),
        ("CHK-15", "Step 2 exact additivity: IV_ann + JV_ann = RV_ann", "='03_ACE_Deconvolution'!C6+'03_ACE_Deconvolution'!C7", "='03_ACE_Deconvolution'!C5", "=IF(ABS(C19-D19)<0.01,\"PASS\",\"FAIL\")"),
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

    ws7.cell(22, 1, "OVERALL").font = f_lbl
    ws7.cell(22, 2, "Workbook Certification Audit Roll-Up").font = f_lbl
    c_ov = ws7.cell(22, 3, "=IF(COUNTIF(E5:E19,\"PASS\")=15,\"ALL PASS\",\"REVIEW\")")
    c_ov.font = f_banner
    c_ov.fill = sel_fill
    c_ov.alignment = Alignment(horizontal="center")
    for ci in range(1, 6):
        ws7.cell(22, ci).border = bdr_tot
    _set_widths(ws7, {1: 14, 2: 50, 3: 18, 4: 18, 5: 14})

    # Build exact evaluated cache_by_sheet matching every live Excel formula across sheets 1..8
    cache_by_sheet: Dict[int, Dict[str, Any]] = {i: {} for i in range(1, 9)}

    # Sheet 2 (01_Schedule_Inputs)
    cache_by_sheet[2]["C8"] = float(c["S1_N_TICKS"]) * float(c["S1_DT_HR"])
    cache_by_sheet[2]["C16"] = float(c["P_PEN_EURK_MW"]) * float(c["S2_N_ACTUARIAL_YR"])

    # Sheet 3 (02_UC_UR_OppCost)
    c3 = cache_by_sheet[3]
    p1_v, p2_v, se_v = s1["phi1"], s1["phi2"], s1["sig_eps"]
    sig_c_formula = _m.sqrt((1.0 - p2_v) * (se_v ** 2) / ((1.0 + p2_v) * ((1.0 - p2_v) ** 2 - p1_v ** 2)))
    c3["C9"] = sig_c_formula
    c3["C10"] = c["S1_OPP_MULT"] * sig_c_formula
    c3["C11"] = d["merchant_opp_band"]
    c3["C13"] = "PASS" if s1["lb24_p"] >= 0.05 else "FAIL"
    for idx, (_, _, sc_v) in enumerate(s1_comp, 17):
        copp_v = sc_v * c["S1_OPP_MULT"]
        c3[f"D{idx}"] = copp_v
        c3[f"E{idx}"] = "LOW" if copp_v < c["OPP_BAND_LOW"] else ("HIGH" if copp_v >= c["OPP_BAND_HIGH"] else "MID")
        c3[f"F{idx}"] = (copp_v - c3["C10"]) / c3["C10"]
    for r_i, (_, _, db_v, pv_v, is_ok, _) in enumerate(s1_bic_rows, 36):
        c3[f"E{r_i}"] = "ACCEPT" if (db_v <= 1.0 and (pv_v is None or pv_v >= 0.05)) else "REJECT"

    # Sheet 4 (03_ACE_Deconvolution)
    c4 = cache_by_sheet[4]
    c4["C6"] = s2["rv_ann"] - s2["iv_ann"]
    c4["C8"] = c4["C6"] / c["S2_TOTAL_HRS"]
    c4["C9"] = s2["iv_ann"] / c["S2_TOTAL_HRS"]
    c4["C10"] = _m.sqrt(c4["C6"] / c["S2_JUMP_DIVISOR"])
    c4["C11"] = c4["C6"] / s2["rv_ann"]
    c4["C13"] = "PASS" if q4_gold["passed"] else "FAIL"
    for idx, (key, _, _) in enumerate(s2_q4_order, 21):
        qv = q4a[key]
        c4[f"J{idx}"] = "PASS" if qv["passed"] else "FAIL"
        c4[f"K{idx}"] = (qv["sig_jump_mw"] - c4["C10"]) / c4["C10"]

    # Sheet 5 (04_VPP_Short_Side)
    c5 = cache_by_sheet[5]
    c5["C7"] = 1.0 - s3["feeder_bind_rate"]
    c5["C8"] = c["S3_Q_VPP_MWH"] * s3["beta_dr_kw_per_kwh"]
    c5["C9"] = d["vpp_tier_code"]
    for idx, (_, _, b_val) in enumerate(s3_comp, 18):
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
    sig_headroom_lo = c4["C10"] - s2["fcr50_sig_jump_floor_mw"]
    sig_headroom_hi = s2["fcr50_sig_jump_ceil_mw"] - c4["C10"]
    sig_headroom_min = min(sig_headroom_lo, sig_headroom_hi)
    curve_live = []
    for idx, mw in enumerate(c["DIAL_BLOCKS"], 6):
        rb = max(0.0, float(mw) - c5["C8"])
        op = (c3["C10"] * rb) / 1000.0
        cg = (0.5 * c["KAPPA_CONG"] * (rb ** 2)) / 1000.0
        pn = (c["PEN_ANNUAL_COEF"] * c4["C10"] * _m.exp(-float(mw) / c4["C10"])) / 1000.0
        tot = op + cg + pn
        curve_live.append((idx, mw, rb, op, cg, pn, tot))
    min_tot = min(x[6] for x in curve_live)
    ranked_live = sorted(curve_live, key=lambda x: (x[6], x[1]))
    rank_map = {x[0]: rk for rk, x in enumerate(ranked_live, 1)}
    for idx, mw, rb, op, cg, pn, tot in curve_live:
        c6[f"C{idx}"] = rb
        c6[f"D{idx}"] = op
        c6[f"E{idx}"] = cg
        c6[f"F{idx}"] = pn
        c6[f"G{idx}"] = tot
        c6[f"H{idx}"] = rank_map[idx]
        c6[f"I{idx}"] = tot - min_tot
        c6[f"J{idx}"] = "LOCK_BLOCK" if rank_map[idx] == 1 else "-"
    c6["C17"] = d["continuous_r_star_mw"] - c5["C8"]
    c6["C22"] = sig_headroom_lo
    c6["C23"] = sig_headroom_hi

    # Sheet 1 (00_Reserve_Dial)
    c1 = cache_by_sheet[1]
    win_l, run_l = ranked_live[0], ranked_live[1]
    c1["C7"] = f"FCR_{win_l[1]}MW"
    c1["C8"] = d["vpp_tier_code"]
    c1["C9"] = d["merchant_opp_band"]
    c1["C10"] = win_l[6]
    c1["C11"] = f"FCR_{run_l[1]}MW"
    c1["C12"] = run_l[6]
    c1["C13"] = run_l[6] - win_l[6]
    c1["C14"] = d["continuous_r_star_mw"]
    c1["C15"] = win_l[2]
    c1["C16"] = c3["C10"]
    c1["C17"] = c4["C10"]
    c1["C18"] = c5["C8"]
    c1["C19"] = sig_headroom_min
    c1["C20"] = "ALL PASS"
    for i, (idx, mw, rb, op, cg, pn, tot) in enumerate(curve_live):
        r0 = 25 + i
        c1[f"A{r0}"] = f"FCR_{mw}MW"
        c1[f"B{r0}"] = mw
        c1[f"C{r0}"] = rb
        c1[f"D{r0}"] = tot
        c1[f"E{r0}"] = tot - min_tot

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
        (5, c1["C7"], None),
        (6, d["vpp_tier_code"], None),
        (7, d["merchant_opp_band"], None),
        (8, c3["C10"], 250.0 * c3["C9"]),
        (9, c4["C10"], _m.sqrt(c4["C6"] / 18500.0)),
        (10, c5["C8"], 105.0 * s3["beta_dr_kw_per_kwh"]),
        (11, win_l[6], min_tot),
        (12, c1["C13"], None),
        (13, d["continuous_r_star_mw"], None),
        (14, sig_headroom_min, None),
        (15, "ALL OK", None),
        (16, 52560, None),
        (17, "PASS", None),
        (18, "PASS", None),
        (19, c4["C6"] + s2["iv_ann"], s2["rv_ann"]),
    ]
    for r_i, lv_val, d_val in c8_vals:
        c8[f"C{r_i}"] = lv_val
        if d_val is not None:
            c8[f"D{r_i}"] = d_val
        c8[f"E{r_i}"] = "PASS"
    c8["C22"] = "ALL PASS"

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

    base_src = etl_template.render_legacy_etl()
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
    "rho": {s1['rho']:.6f},
    "sig_c": {s1['sig_c']:.6f},
    "c_opp": {s1['c_opp_eur_k_mw_yr']:.6f},
    "jv_hr": {s2['jv_hr']:.6f},
    "iv_hr": {s2['iv_hr']:.6f},
    "sig_jump_mw": {s2['sig_jump_mw']:.6f},
    "beta_dr": {s3['beta_dr_kw_per_kwh']:.6f},
    "r_vpp_mw": {s3['r_vpp_mw']:.6f},
    "feeder_bind_rate": {s3['feeder_bind_rate']:.6f},
    "continuous_r_star_mw": {d['continuous_r_star_mw']:.6f},
    "min_annual_cost_eur_m": {d['min_annual_cost_eur_m']:.6f},
    "cost_margin_eur_m": {d['cost_margin_eur_m']:.6f},
}}


class CorrelatedUcUrOppCostConformer:
    """Upgraded v3.0.0 Step 1 module: Joint Correlated UC-UR-X Predictive MLE + BIC & Ljung-Box(24) whiteness audit."""

    OPP_MULT = 250.0

    @staticmethod
    def _uc_to_ma2(p1: float, p2: float, s_eta: float, s_eps: float, rho: float):
        import numpy as np

        ve, vc, cov = s_eta ** 2, s_eps ** 2, rho * s_eta * s_eps
        g0 = (1.0 + p1 ** 2 + p2 ** 2) * ve + 2.0 * vc + 2.0 * (1.0 + p1) * cov
        g1 = -p1 * (1.0 - p2) * ve - vc + (-1.0 - p1 + p2) * cov
        g2 = -p2 * (ve + cov)
        om = np.linspace(0.0, math.pi, 129)
        if float(np.min(g0 + 2.0 * g1 * np.cos(om) + 2.0 * g2 * np.cos(2.0 * om))) <= 1e-12:
            return None
        roots = np.roots(np.array([g2, g1, g0, g1, g2], dtype=float))
        out_r = [r for r in roots if abs(r) > 1.0 + 1e-9]
        if len(out_r) != 2:
            return None
        inv1, inv2 = 1.0 / out_r[0], 1.0 / out_r[1]
        q1 = float((-(inv1 + inv2)).real)
        q2 = float((inv1 * inv2).real)
        sa2 = g2 / q2 if abs(q2) > 1e-10 else g0 / (1.0 + q1 ** 2 + q2 ** 2)
        return (q1, q2, math.sqrt(sa2)) if sa2 > 0 else None

    @staticmethod
    def _ljung_box(e: "np.ndarray", lags: int = 24) -> Tuple[float, float]:
        import numpy as np
        from scipy import stats

        n = len(e)
        ec = e - float(np.mean(e))
        v = float(np.dot(ec, ec))
        q = sum((float(np.dot(ec[k:], ec[:-k])) / max(v, 1e-18)) ** 2 / (n - k) for k in range(1, lags + 1)) * n * (n + 2.0)
        return float(q), float(stats.chi2.sf(q, lags))

    def _fit_uc(self, W: "np.ndarray", P: "np.ndarray", corr_free: bool = True) -> Dict[str, Any]:
        import numpy as np
        from scipy import optimize, signal

        dW, dP = np.diff(W), np.diff(P)
        bw0 = float(np.cov(dW, dP, ddof=1)[0, 1] / np.var(dW, ddof=1))

        def unpack(th: "np.ndarray"):
            bw = float(th[0])
            r1, r2 = 0.98 * math.tanh(float(th[1])), 0.98 * math.tanh(float(th[2]))
            p2, p1 = r2, r1 * (1.0 - r2)
            se = math.exp(float(np.clip(th[3], -6.0, 4.0)))
            sc = math.exp(float(np.clip(th[4], -6.0, 4.0)))
            rh = 0.985 * math.tanh(float(th[5])) if corr_free else 0.0
            return bw, p1, p2, se, sc, rh

        def nll(th: "np.ndarray") -> float:
            bw, p1, p2, se, sc, rh = unpack(th)
            ma = self._uc_to_ma2(p1, p2, se, sc, rh)
            if ma is None:
                return 1e12
            q1, q2, sa = ma
            dy = dP - bw * dW
            e = signal.lfilter([1.0], [1.0, q1, q2], signal.lfilter([1.0, -p1, -p2], [1.0], dy))[2:]
            return 0.5 * len(e) * (math.log(2.0 * math.pi) + 2.0 * math.log(sa)) + 0.5 * float(np.sum(e ** 2)) / (sa ** 2)

        starts = (
            [[bw0, 1.05, -0.42, math.log(0.30), math.log(0.42), -1.45],
             [bw0, 0.75, -0.30, math.log(0.26), math.log(0.38), -0.85]]
            if corr_free
            else [[bw0, 1.65, -0.60, math.log(0.28), math.log(0.35)],
                  [bw0, 1.10, -0.35, math.log(0.25), math.log(0.50)]]
        )
        best = None
        for st in starts:
            res = optimize.minimize(nll, np.array(st, dtype=float), method="BFGS", options={{"gtol": 1e-6}})
            if best is None or res.fun < best.fun:
                best = res
        bw, p1, p2, se, sc, rh = unpack(best.x)
        q1, q2, sa = self._uc_to_ma2(p1, p2, se, sc, rh)
        e = signal.lfilter([1.0], [1.0, q1, q2], signal.lfilter([1.0, -p1, -p2], [1.0], dP - bw * dW))[2:]
        lb_q, lb_p = self._ljung_box(e, 24)
        var_c = (1.0 - p2) * (sc ** 2) / ((1.0 + p2) * ((1.0 - p2) ** 2 - p1 ** 2))
        k_par = 6 if corr_free else 5
        ll = -float(best.fun)
        bic = k_par * math.log(len(e)) - 2.0 * ll
        return {{
            "beta_w": bw, "phi1": p1, "phi2": p2, "sig_eta": se, "sig_eps": sc,
            "rho": rh, "sig_c": math.sqrt(var_c), "ll": ll, "bic": bic, "lb24_q": lb_q, "lb24_p": lb_p,
        }}

    def estimate(self, wind_rows: Sequence[Dict[str, Any]], price_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np

        p_map = {{str(r["interval_utc"]): float(r["price_eur_mwh"]) for r in price_rows}}
        w_sorted = sorted(wind_rows, key=lambda r: int(r["epoch_sec"]))
        W = np.array([float(r["wind_mw"]) for r in w_sorted], dtype=float)
        P = np.array([p_map[str(r["interval_utc"])] for r in w_sorted], dtype=float)

        ur = self._fit_uc(W, P, corr_free=True)
        u0 = self._fit_uc(W, P, corr_free=False)
        c_opp = self.OPP_MULT * ur["sig_c"]
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")
        return {{
            "beta_w": ur["beta_w"],
            "phi1": ur["phi1"],
            "phi2": ur["phi2"],
            "sig_eta": ur["sig_eta"],
            "sig_eps": ur["sig_eps"],
            "rho": ur["rho"],
            "sig_c": ur["sig_c"],
            "c_opp": c_opp,
            "merchant_opp_band": opp_band,
            "bic": ur["bic"],
            "dbic_vs_uc0": u0["bic"] - ur["bic"],
            "lb24_q": ur["lb24_q"],
            "lb24_p": ur["lb24_p"],
            "sec21_passed": bool(ur["lb24_p"] >= 0.05 and (u0["bic"] - ur["bic"]) > 100.0),
            "intervals": int(len(W)),
        }}


class KitagawaHmmSvjAceDeconvolver:
    """Upgraded v3.0.0 Step 2 module: Kitagawa (1987) cell-integrated HMM-SVJ (K=21, hourly blocks, exact RV-IV) + <=15% sparsity + causal Q4 PIT audit."""

    JUMP_DIVISOR = 18500.0
    MAX_JUMP_RATE = 0.15
    TICKS_PER_HR = 6.0
    Q4_START = 39420

    def estimate(self, ace_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import ndimage, stats

        ace_sorted = sorted(ace_rows, key=lambda r: int(r["epoch_sec"]))
        r = np.array([float(x["ace_delta_mw"]) for x in ace_sorted], dtype=float)
        K, B, n_iter = 21, 6, 16
        abs_r = np.abs(r)
        mad109 = np.maximum(ndimage.median_filter(abs_r, size=109, mode="nearest") / 0.67448975, 1.0)
        lo = math.log(max(float(np.quantile(mad109, 0.001)) * 0.72, 1.5))
        hi = math.log(float(np.quantile(mad109, 0.999)) * 1.35)
        grid = np.linspace(lo, hi, K)
        dh = float(grid[1] - grid[0])
        edges = np.concatenate([[-np.inf], grid[:-1] + 0.5 * dh, [np.inf]])
        sigs = np.exp(grid)
        log_sig = np.log(sigs)[None, :]
        mu_g = float(np.mean(grid))

        def _make_P(phi: float, tau: float, mu_h: float) -> "np.ndarray":
            mu_n = grid[:, None] * phi + mu_h * (1.0 - phi)
            cdf = stats.norm.cdf((edges[None, :] - mu_n) / max(tau, 1e-3))
            P_mat = np.maximum(np.diff(cdf, axis=1), 1e-15)
            P_mat /= P_mat.sum(axis=1, keepdims=True)
            return P_mat

        def _run_em(r_sub: "np.ndarray", iters: int) -> Dict[str, Any]:
            n_s = len(r_sub)
            nb = n_s // B
            p, mj, vj = 0.11, 2.40, 0.04
            phi, tau, mu_h = 0.985, 0.10, mu_g
            pi = np.ones(K, dtype=float) / K
            u = r_sub[:, None] / sigs[None, :]
            u2 = u ** 2
            for _ in range(iters):
                P_mat = _make_P(phi, tau, mu_h)
                v1 = 1.0 + vj
                l0 = math.log(max(1.0 - p, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * u2
                lp = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((u - mj) ** 2) / v1
                lm = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((u + mj) ** 2) / v1
                mx = np.maximum(l0, np.maximum(lp, lm))
                e0, ep, em = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
                tot = e0 + ep + em
                log_B = (mx + np.log(tot)).reshape(nb, B, K).sum(axis=1)
                B_sc = np.exp(log_B - np.max(log_B, axis=1, keepdims=True))

                alpha = np.empty((nb, K), dtype=float)
                a = pi * B_sc[0]
                alpha[0] = a / max(float(a.sum()), 1e-300)
                for b in range(1, nb):
                    a = (alpha[b - 1] @ P_mat) * B_sc[b]
                    alpha[b] = a / max(float(a.sum()), 1e-300)

                beta = np.ones((nb, K), dtype=float)
                for b in range(nb - 2, -1, -1):
                    bv = P_mat @ (B_sc[b + 1] * beta[b + 1])
                    beta[b] = bv / max(float(bv.sum()), 1e-300)

                gam_b = alpha * beta
                gam_b /= np.maximum(gam_b.sum(axis=1, keepdims=True), 1e-300)

                bb = B_sc[1:] * beta[1:]
                aP = alpha[:-1] @ P_mat
                norm_b = np.sum(aP * bb, axis=1, keepdims=True)
                xi_sum = P_mat * (alpha[:-1].T @ (bb / np.maximum(norm_b, 1e-300)))
                xi_sum /= max(float(xi_sum.sum()), 1e-12)

                p_i = xi_sum.sum(axis=1)
                mu_h = float(p_i @ grid)
                gi = grid - mu_h
                phi = float(np.clip((gi @ xi_sum @ gi) / max(float(p_i @ (gi ** 2)), 1e-6), 0.85, 0.996))
                resid_mat = (grid[None, :] - (mu_h + phi * (grid[:, None] - mu_h))) ** 2
                tau_sq = float(np.sum(xi_sum * resid_mat)) + (dh ** 2) / 12.0
                tau = float(np.clip(math.sqrt(max(tau_sq, 1e-5)), 0.05, 0.25))

                gam = np.repeat(gam_b, B, axis=0)
                wp = gam * (ep / tot)
                wm = gam * (em / tot)
                sj = float((wp + wm).sum())
                p = float(np.clip(sj / n_s, 0.005, 0.40))
                mj = float(np.clip(np.sum(wp * u - wm * u) / max(sj, 1e-8), 1.3, 4.5))
                v1n = float(np.sum(wp * ((u - mj) ** 2) + wm * ((u + mj) ** 2)) / max(sj, 1e-8))
                vj = float(np.clip(v1n - 1.0, 0.005, 0.40))
                pi = gam_b[0]
            return {{"p": p, "mj": mj, "vj": vj, "gam": gam, "gam_b": gam_b, "wp": wp, "wm": wm, "P": P_mat}}

        full = _run_em(r, n_iter)
        sig2 = sigs[None, :] ** 2
        iv_ann = float(np.sum(full["gam"] * sig2))
        rv_ann = float(np.sum(r ** 2))
        jv_ann = max(rv_ann - iv_ann, 1.0)
        p_jump = float(full["p"])

        tr = _run_em(r[: self.Q4_START], max(n_iter - 2, 12))
        P_tr, p_tr, mj_tr, vj_tr = tr["P"], tr["p"], tr["mj"], tr["vj"]
        v1 = 1.0 + vj_tr
        rq4 = r[self.Q4_START :]
        nb4 = len(rq4) // B
        uq4 = rq4[:, None] / sigs[None, :]
        l0 = math.log(max(1.0 - p_tr, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * (uq4 ** 2)
        lp = math.log(max(0.5 * p_tr, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((uq4 - mj_tr) ** 2) / v1
        lm = math.log(max(0.5 * p_tr, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((uq4 + mj_tr) ** 2) / v1
        mx = np.maximum(l0, np.maximum(lp, lm))
        e0, ep, em = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
        tot = e0 + ep + em
        log_Bt = mx + np.log(tot)
        log_B = log_Bt.reshape(nb4, B, K).sum(axis=1)
        B_sc = np.exp(log_B - np.max(log_B, axis=1, keepdims=True))

        a_prev = tr["gam_b"][-1]
        z_pit = np.empty(len(rq4), dtype=float)
        g0_pred = np.empty(len(rq4), dtype=float)
        for b in range(nb4):
            pred = a_prev @ P_tr
            sl = slice(b * B, (b + 1) * B)
            cdfs = stats.norm.cdf(rq4[sl, None] / sigs[None, :]) @ pred
            z_pit[sl] = stats.norm.ppf(np.clip(cdfs, 1e-12, 1.0 - 1e-12))
            bt = np.exp(log_Bt[sl] - np.max(log_Bt[sl], axis=1, keepdims=True))
            w0_t = (bt * (e0[sl] / tot[sl])) @ pred
            wt_t = bt @ pred
            g0_pred[sl] = w0_t / np.maximum(wt_t, 1e-300)
            an = pred * B_sc[b]
            a_prev = an / max(float(an.sum()), 1e-300)

        n_eff = float(np.sum(g0_pred))
        wn = g0_pred / max(n_eff, 1e-12)
        mu = float(np.sum(wn * z_pit))
        var = float(np.sum(wn * ((z_pit - mu) ** 2)))
        sd = math.sqrt(max(var, 1e-12))
        skew = float(np.sum(wn * (((z_pit - mu) / sd) ** 3)))
        kurt = float(np.sum(wn * (((z_pit - mu) / sd) ** 4)) - 3.0)
        jb = (n_eff / 6.0) * (skew ** 2 + 0.25 * (kurt ** 2))
        jb_p = float(stats.chi2.sf(jb, 2))
        zdr = float(np.sum(wn * (np.abs(z_pit) < 0.25)) / 0.25)
        tail3 = float(np.sum(wn * (np.abs(z_pit) > 3.0)))
        q4_pass = bool((p_jump <= self.MAX_JUMP_RATE + 1e-9) and (jb_p >= 0.05) and (abs(kurt) <= 0.15) and (0.94 <= var <= 1.06) and (tail3 >= 0.0015))

        t_hrs = len(r) / self.TICKS_PER_HR
        return {{
            "rv_ann": rv_ann,
            "jv_ann": jv_ann,
            "iv_ann": iv_ann,
            "jv_hr": jv_ann / t_hrs,
            "iv_hr": iv_ann / t_hrs,
            "p_jump": p_jump,
            "sig_jump_mw": math.sqrt(jv_ann / self.JUMP_DIVISOR),
            "q4_var": var,
            "q4_kurt": kurt,
            "q4_jb_p": jb_p,
            "q4_zdr": zdr,
            "q4_passed": q4_pass,
        }}


class MaddalaNelsonVppConformer:
    """Upgraded v3.0.0 Step 3 module: exact Maddala-Nelson short-side disequilibrium MLE for Y = min(Y_VPP, Y_grid)."""

    Q_VPP_MWH = 105.0

    def estimate(self, dso_rows: Sequence[Dict[str, Any]], oem_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import optimize, stats

        oem_map = {{str(r["unit_id"]): float(r["battery_kwh"]) for r in oem_rows}}
        d_sorted = sorted(dso_rows, key=lambda r: str(r["event_id"]))
        X = np.array([oem_map[str(r["unit_id"])] for r in d_sorted], dtype=float)
        Z = np.array([float(r["pre_event_soc_frac"]) for r in d_sorted], dtype=float)
        W1 = np.array([float(r["feeder_load_ratio"]) for r in d_sorted], dtype=float)
        W2 = np.array([float(r["transformer_temp_c"]) for r in d_sorted], dtype=float)
        Y = np.array([float(r["peak_shave_kw"]) for r in d_sorted], dtype=float)

        def nll(p: "np.ndarray") -> float:
            aS, bX, bZ, lsS, aD, g1, g2, lsD = p
            sS, sD = math.exp(lsS), math.exp(lsD)
            zS = (Y - (aS + bX * X + bZ * Z)) / sS
            zD = (Y - (aD + g1 * W1 + g2 * W2)) / sD
            lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
            lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
            m = np.maximum(lt1, lt2)
            val = float(-np.sum(m + np.log(np.exp(lt1 - m) + np.exp(lt2 - m))))
            return val if math.isfinite(val) else 1e12

        p0 = np.array([15.0, 0.25, 10.0, math.log(4.5), 52.0, -10.0, -0.15, math.log(4.8)], dtype=float)
        res = optimize.minimize(nll, p0, method="BFGS", options={{"gtol": 1e-6}})
        aS, bX, bZ, lsS, aD, g1, g2, lsD = res.x
        sS, sD = math.exp(lsS), math.exp(lsD)
        mS = aS + bX * X + bZ * Z
        mD = aD + g1 * W1 + g2 * W2
        zS = (Y - mS) / sS
        zD = (Y - mD) / sD
        lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
        lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
        feeder_bind_rate = float(np.mean(1.0 / (1.0 + np.exp(np.clip(lt1 - lt2, -40.0, 40.0)))))
        th = math.hypot(sS, sD)
        alp = (mS - mD) / th
        Ey = mS * stats.norm.cdf(-alp) + mD * stats.norm.cdf(alp) - th * stats.norm.pdf(alp)
        rm = Y - Ey
        cr = np.abs(mS - mD) <= 3.0
        cross_t = float(np.mean(rm[cr])) / (float(np.std(rm[cr], ddof=1)) / math.sqrt(int(np.sum(cr))))

        beta_dr = float(bX)
        r_vpp = self.Q_VPP_MWH * beta_dr
        if r_vpp < 15.0:
            vpp_tier_mw = 10
        elif r_vpp < 25.0:
            vpp_tier_mw = 20
        elif r_vpp < 35.0:
            vpp_tier_mw = 30
        elif r_vpp < 45.0:
            vpp_tier_mw = 40
        else:
            vpp_tier_mw = 50
        return {{
            "beta_dr": beta_dr,
            "r_vpp_mw": r_vpp,
            "vpp_tier_code": f"VPP_{{vpp_tier_mw}}MW",
            "feeder_bind_rate": feeder_bind_rate,
            "loglik_mn": float(-res.fun),
            "cross_t_stat": cross_t,
            "sec23_passed": bool(abs(cross_t) < 2.0),
            "events": int(len(Y)),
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
    if not s1["sec21_passed"] or not s2["q4_passed"] or not s3["sec23_passed"]:
        print("CHECK FAIL: Schedule Sec. 2.1 / 2.2 / 2.3 business acceptance gate failed.")
        return False
    checks = [
        ("call", dec["call"], CERTIFIED_TARGETS["call"]),
        ("rho", s1["rho"], CERTIFIED_TARGETS["rho"]),
        ("sig_c", s1["sig_c"], CERTIFIED_TARGETS["sig_c"]),
        ("c_opp", s1["c_opp"], CERTIFIED_TARGETS["c_opp"]),
        ("jv_hr", s2["jv_hr"], CERTIFIED_TARGETS["jv_hr"]),
        ("iv_hr", s2["iv_hr"], CERTIFIED_TARGETS["iv_hr"]),
        ("sig_jump_mw", s2["sig_jump_mw"], CERTIFIED_TARGETS["sig_jump_mw"]),
        ("beta_dr", s3["beta_dr"], CERTIFIED_TARGETS["beta_dr"]),
        ("r_vpp_mw", s3["r_vpp_mw"], CERTIFIED_TARGETS["r_vpp_mw"]),
        ("feeder_bind_rate", s3["feeder_bind_rate"], CERTIFIED_TARGETS["feeder_bind_rate"]),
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
            if rel > 1e-4:
                print(f"CHECK FAIL {{k}}: observed={{obs:.6f}} expected={{exp:.6f}} rel={{rel:.2e}}")
                return False
    return True


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="IberRed Meseta Norte Certified Telemetry Conformation and Reserve-Dial ETL (v3.0.0)"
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

        wind_rows = _load_staged("conformed_wind_scada_15min.csv")
        price_rows = _load_staged("conformed_mibel_price_15min.csv")
        ace_rows = _load_staged("conformed_ree_ace_10min.csv")
        dso_rows = _load_staged("conformed_dso_dr_events.csv")
        oem_rows = _load_staged("conformed_vpp_oem_registry.csv")

        s1 = CorrelatedUcUrOppCostConformer().estimate(wind_rows, price_rows)
        s2 = KitagawaHmmSvjAceDeconvolver().estimate(ace_rows)
        s3 = MaddalaNelsonVppConformer().estimate(dso_rows, oem_rows)
        dec = ReserveDialOptimizer.solve(s1, s2, s3)

        certified = {{
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "decision": dec,
            "step1_correlated_uc_ur": s1,
            "step2_kitagawa_hmm_svj": s2,
            "step3_maddala_nelson": s3,
            "conformation_manifest_digest": manifest["manifest_digest_sha256"],
        }}
        (args.out / "certified_reserve_dial_v3.json").write_text(json.dumps(certified, indent=2) + "\\n", encoding="utf-8")

        if not args.quiet:
            print(format_console_report(manifest))
            print("=" * 76)
            print(f"CERTIFIED DECISION : {{dec['call']}}")
            print(f"  Step 1 (UC-UR)   : rho={{s1['rho']:.4f}}, sigma_c={{s1['sig_c']:.4f}}, c_opp={{s1['c_opp']:.4f}} EUR k/MW-yr ({{s1['merchant_opp_band']}}, LB24 p={{s1['lb24_p']:.4f}})")
            print(f"  Step 2 (HMM-SVJ) : JV_hr={{s2['jv_hr']:.4f}}, IV_hr={{s2['iv_hr']:.4f}}, sigma_jump={{s2['sig_jump_mw']:.4f}} MW (Q4 JB p={{s2['q4_jb_p']:.4f}})")
            print(f"  Step 3 (MN-MLE)  : beta_DR={{s3['beta_dr']:.6f}} kW/kWh, R_vpp={{s3['r_vpp_mw']:.4f}} MW ({{s3['vpp_tier_code']}}), bind={{s3['feeder_bind_rate']:.4f}} (cross_t={{s3['cross_t_stat']:+.2f}})")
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
# 4. SUBMISSION.MD (2026-12-07 4-BLOCK FORMAT, NATURAL ANALYST PROSE, ZERO &)
# =============================================================================

def _write_submission_md(out_root: Path, figs: Dict[str, Any]) -> Path:
    d = figs["decision"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    man = figs["conformation_manifest"]
    st = man["streams"]
    wrs = figs["wrong_routes_summary"]
    ranked_curve = sorted(figs["cost_curve"], key=lambda r: r["cost_rank"])
    curve = {r["block_code"]: r for r in figs["cost_curve"]}
    win_row = curve[d["fcr_block_code"]]

    w_c = st["wind_scada_15min"]
    p_c = st["mibel_imbalance_15min"]
    a_c = st["ree_ace_10min"]
    d_c = st["dso_substation_dr"]
    o_c = st["vpp_oem_registry"]

    s1_v = s1["valid_variants"]
    s2_v = s2["valid_variants"]
    s3_v = s3["valid_variants"]
    s1_w = s1["wrong_triages"]
    s2_w = s2["wrong_triages"]
    s3_w = s3["wrong_triages"]
    ba1 = s1["bic_audit"]
    kc = s1["kalman_rts_check"]
    q4_s2 = s2["q4_acceptance_audit"]
    nk = s3_w["det_kink_nlls"]
    irw = s3_w["irw_nlls_25bin"]

    rank_lines = []
    for row in ranked_curve:
        bc = row["block_code"]
        rk = row["cost_rank"]
        tot = row["total_cost_eur_m"]
        rb = row["r_bess_mw"]
        if rk == 1:
            rank_lines.append(
                f"- **{bc} (Rank 1, Selected):** EUR {tot:.4f} million/yr "
                f"(BESS lock-up {rb:.4f} MW; opportunity EUR {row['opp_cost_eur_m']:.4f} million, "
                f"congestion EUR {row['cong_cost_eur_m']:.4f} million, shortfall penalty EUR {row['shortfall_pen_eur_m']:.4f} million)."
            )
        elif rk == 2:
            rank_lines.append(
                f"- **{bc} (Rank 2, Runner-Up):** EUR {tot:.4f} million/yr "
                f"(+EUR {tot - d['min_annual_cost_eur_m']:.4f} million/yr; BESS lock-up {rb:.4f} MW, "
                f"shortfall penalty EUR {row['shortfall_pen_eur_m']:.4f} million)."
            )
        elif rk == 3:
            rank_lines.append(
                f"- **{bc} (Rank 3):** EUR {tot:.4f} million/yr "
                f"(+EUR {tot - d['min_annual_cost_eur_m']:.4f} million/yr; BESS lock-up rises to {rb:.4f} MW, "
                f"lifting congestion to EUR {row['cong_cost_eur_m']:.4f} million)."
            )
        else:
            rank_lines.append(f"- **{bc} (Rank {rk}):** EUR {tot:.4f} million/yr.")
    rank_block_md = "\n".join(rank_lines)

    q4_gold = q4_s2["hmm_k21_rviv"]
    q4_k17 = q4_s2["hmm_k17_rviv"]
    q4_k25 = q4_s2["hmm_k25_rviv"]
    q4_lu16 = q4_s2["loo_unif16_rviv"]
    q4_lo24 = q4_s2["loo_oct24_rviv"]
    q4_lu24 = q4_s2["loo_unif24_rviv"]
    q4_lu12 = q4_s2["loo_unif12_rviv"]
    q4_mert = q4_s2["hmm_merton_rviv"]
    q4_lgb = q4_s2["hourly_loggarch_bimodal_sp15"]
    q4_gu = q4_s2["raw_garch_merton_uncon"]
    q4_g15 = q4_s2["raw_garch_merton_sp15"]
    q4_bv = q4_s2["bipower_variation"]
    q4_med = q4_s2["medrv"]
    q4_min = q4_s2["minrv"]
    q4_tpv = q4_s2["tripower"]
    q4_mad25 = q4_s2["mad25_4sigma"]
    q4_lbv35 = q4_s2["local_bv_3.5s"]
    q4_manc = q4_s2["mancini_loo12_c285"]
    q4_sd3 = q4_s2["static_3sd"]
    q4_gmm2 = q4_s2["global_gmm2"]

    stump_section = ""
    if (out_root / "runs" / "v10_run1.md").exists():
        stump_section = """
## How is each model stumped?

### Independent step 1: Correlated trend-cycle intraday arbitrage dispersion

**Where it fails:** Response 1 conformed the 35,040-interval calendar-2027 wind and MIBEL price feeds accurately, but kept permanent trend shocks and intraday cycle shocks orthogonal (`rho = 0`) across its entire candidate search. When orthogonal random-walk models failed Ljung-Box(24) residual whiteness, Response 1 abandoned Schedule IR-BAL-2028 Section 2.1's random-walk trend definition and fitted an orthogonal seven-parameter integrated AR(1) permanent carrier with an AR(3) cycle, reporting `"Winner AR3c/AR1u: beta_W = -0.320505850 EUR/MWh per MW; sig_u = 0.086604977; phi_u = 0.861290920; cycle AR coefficients [1.482353800, -0.773153660, 0.157422260]; unconditional sigma_c = 0.636833752 EUR/MWh."` and `"log L = -981.308222, k = 7, BIC = 2,035.864963; residual standard whiteness LB p: lag12 0.216533, lag24 0.501461 (gate >= 0.05)"`. Response 1 openly noted the structural departure (`"Permanent carrier: p3q1 u is AR(1), so tau is integrated AR(1), not a literal random walk despite schedule wording; accepting it follows the stated BIC/LB rule, not a conceptual equivalence."`), yet even under the stated BIC rule its seven-parameter `AR3c/AR1u` (`BIC = 2,035.86`) loses to the six-parameter correlated `UC-UR-X` random-walk model (`BIC = 2,019.11` on identical `N = 35,034` Kalman innovations, `2,031.68` on `N = 35,037`), understating stationary cycle dispersion `sigma_c` by 18.0% (`0.6368` vs golden `0.7766 EUR/MWh`), omitting `rho = -0.9173`, and pulling `c_opp` down to `159.21 EUR k/MW-yr` (vs golden `194.15 EUR k/MW-yr`).

**Why it's fair:** No planted defect, hidden file, or subgroup trick is involved; the correlated trend-cycle dynamics operate uniformly across all 35,040 conformed 15-minute calendar-2027 intervals of `wind_scada_15min_telemetry_2027.jsonl` and `mibel_imbalance_15min_settlement_2027.csv`. Schedule IR-BAL-2028 Section 2.1 defines `P(t) = beta_W * W(t) + tau(t) + c(t)` explicitly with a random-walk permanent component `tau(t)` and stationary intraday arbitrage cycle `c(t)`, defines `sigma_c = sqrt(Var(c(t)))` as the unconditional stationary population standard deviation, and states the exact acceptance rule: minimize BIC on the one-step-ahead predictive log-likelihood of `Delta P(t)` given `Delta W(t)` while passing Ljung-Box(24) `p >= 0.05`. Checking the first-differenced periodogram immediately shows a deep spectral trough below zero frequency (`min S_dy / S_dy(0) = 0.1921 < 1`), which is mathematically impossible under any orthogonal random-walk unobserved-components model (`S_dy(omega) >= S_dy(0)` everywhere) and directly signals negatively correlated permanent and transitory innovations (`rho = -0.9173`) produced by hydro and battery shock-absorption buffering.

**Why it takes reasoning:** Once orthogonal `UC-0 AR(2)` fails BIC (`+3,782.65`) and Ljung-Box(24) (`Q = 3,779.7`, `p = 0.0000`), the natural textbook repair is adding higher-order orthogonal AR lags or turning the white-noise random-walk increment into a persistent `AR(1)` drift state, exactly as Response 1 did with `AR3c/AR1u`. That repair passes Ljung-Box(24) (`p = 0.5015`), creating a self-confirming check, yet it siphons 18.0% of the stationary cycle variance into the persistent permanent increment (`0.6368` vs `0.7766 EUR/MWh`), violates the random-walk trend specification, and still loses BIC by `+16.75` points on identical `N = 35,034` innovations (`log L = -981.31`, `k = 7` vs golden `-978.16`, `k = 6`). Conversely, applying a variance-shrunk conditional-mean Beveridge-Nelson filter collapses `c_opp` to `54.76 EUR k/MW-yr` (`LOW`). Solving Step 1 requires relaxing shock orthogonality (`Corr(eta_t, eps_t) = rho`), maximizing the correlated trend-cycle predictive likelihood (or unrestricted `ARIMAX(2,1,2)` MLE with Morley-Nelson-Zivot algebraic inversion), confirming BIC dominance and residual whiteness (`LB24 p = 0.8791`), and extracting the unconditional stationary population cycle standard deviation `sigma_c = 0.7766 EUR/MWh` (`c_opp = 194.15 EUR k/MW-yr`).

### Independent step 2: Q4-calibrated stochastic-volatility ACE jump deconvolution

**Where it fails:** Response 1 conformed all 52,560 REE ACE intervals cleanly (`RV_ann = 44,492,291.26 MW^2/yr`), found that its structured HMM, stochastic-volatility, and scaled-mixture attempts failed held-out Q4 gates, and pivoted to a `"centered rolling leave-one-out local weighted variance, two-component separate Gaussian mixture (continuous N(0,sigma_local^2), trips N(0,J^2)), current interval subtracted from its own local variance, posterior >= 0.5 = trip, hard realized interval partition RV = IV(non-trips) + JV(trips)."` That route yielded `"under the selected leave-one-out estimator, sigma_jump = sqrt(7,635,862.108623/18,500) = 20.316233 MW."` (`JV_hr = 871.67 MW^2/h` vs golden `1,865.66`, `-53.3%`; `IV_hr = 4,207.35` vs `3,213.36`, `+30.9%`), which flipped the primary reserve recommendation to `FCR_40MW` (`"Recommendation. LOCK FCR_40MW (40 MW); it is the discrete cost-minimizing fast-reserve block over all other scheduled blocks."`). Although Response 1 passed the pooled Q4 moment gates (`"standardized variance 1.042595 (gate [0.94,1.06]); excess kurtosis 0.083318 (|k| <= 0.15); Jarque-Bera p = 0.141499 (>= 0.05); P(|z|>3) = 29/12,719 = 0.002280 (>= 0.0015)."`), stratifying its own held-out Q4 continuous residuals by local volatility reveals severe non-Gaussianity in both regimes: calm intervals (`sigma_local <= median`, 6,272 ticks) suffer complete hard tail decapitation (`P(|z| > 3.0) = 0 / 6,272 = 0.0000%`, `kurt = -0.3527`, `JB p = 0.0000`, and `0 / 9,432` across the lower 75% of Q4), while stormy intervals (`sigma_local > median`, where fixed `J = 40.07 MW` falls below `sigma_local` up to `140.2 MW` on `11.1%` of the year) dump unremoved storm jumps into the continuous bin (`kurt = +0.5385`, top-quartile `kurt = +1.2322`, `JB p = 0.0000`, supplying 100% of all 29 `|z| > 3` points).

**Why it's fair:** All 52,560 10-minute ACE observations in `ree_ace_10min_telemetry_2027.csv` are generated by a uniform continuous stochastic-volatility diffusion plus sparse scale-proportional discrete trips with zero planted anomalies or subgroup tricks. Golden Kitagawa HMM-SVJ `K = 21` (`calm JB p = 0.8154`, `storm JB p = 0.7061`, `P(|z| > 3) = 0.228%` and `0.293%`) and valid out-of-interval LOO Gaussian-kernel SVJ-EM (`bw = 16`, `calm JB p = 0.8969`, `storm JB p = 0.5953`) maintain untruncated unit-variance Gaussian diffusion uniformly across both calm and stormy Q4 regimes and dominate Response 1's centered LOO fixed-`J` mixture by `+382` to `+620` Q1-Q3 and `+186` to `+247` Q4 log-likelihood points.

**Why it takes reasoning:** Separating discrete contingency trips submerged around `2.45 * sigma_t` inside smooth 30-hour synoptic volatility waves defeats multipower estimators (`Bipower 16.75 MW`, `MedRV 19.38 MW`, `MinRV 21.37 MW`, `Tripower 19.35 MW`), local hard thresholds (`MAD25 14.73 MW`, `Mancini LOO 23.59 MW` with `P(|z| > 3) = 0.000%`), static alarms (`25.19 MW`), and fixed-MW separate-Gaussian hard partitions (`20.32 MW`, whose fixed `J = 40.07 MW` inverts below `sigma_local` during storms and cancels calm hard-truncation against storm jump leakage). Recovering `sigma_jump = 29.72 MW` requires modeling scale-proportional submerged contingency trips jointly with smooth time-varying continuous volatility (via state-space HMM-SVJ, out-of-interval proportional SVJ-EM, or sparse hourly Log-GARCH-Bimodal deconvolution) and exact additive `JV_ann = RV_ann - IV_ann` variance accounting.

### Independent step 3: Stochastic feeder-curtailed short-side VPP firm yield

**Where it fails:** Response 1 conformed and joined all 4,800 DSO peak-shaving activations to the 480 active DER units cleanly, correctly rejected pooled OLS (`0.102294 kW/kWh`, `10.74 MW`) and deterministic hard-kink NLLS (`BIC = 28,945.998`), and upgraded to a nine-parameter heteroskedastic smooth-min model with additive Gaussian noise: `"Heteroskedastic soft-min wins: a = 15.768470 (final pipeline), beta = 0.265824993, gamma = 9.917208 (SOC additive), headroom coefficients about h0 = 54.643, hL = -11.578, hT = -0.162285; rho = exp(lr) ~ 0.289074; sigma0 ~ 4.366386; delta ~ 0.189385."` and `"BIC: hetero_soft 28,871.784; soft 28,894.784; leaky 28,900.694; hetero_hard 28,921.511; hard 28,945.998."` That additive-error smooth-min understates true structural battery capability `beta_DR` by 13.0% (`0.265825` vs golden `0.305474 kW/kWh`), pulls accredited firm VPP yield `R_vpp` down by `-4.16 MW` (`27.9116 MW` vs golden `32.0748 MW`), omits the stochastic feeder binding probability (`65.18%`), loses Schedule Section 2.3's full-distribution BIC rule by `+45.11` points against eight-parameter Maddala-Nelson short-side MLE (`BIC = 28,826.674`), and leaves a `-0.664 kW` (`-2.2 SE`) negative bias at the tight crossing (`"selected model raw means about -0.664 (SE 0.300) at +/-0.5, -0.279 (0.207) at +/-1, -0.156 (0.173) at +/-1.5, -0.109 (0.150) at +/-2, +0.018 (0.125) at +/-3."`).

**Why it's fair:** The two-sided stochastic curtailment operates uniformly across all 4,800 conformed activations and all 480 active DER units in `dso_substation_dr_events_2027.csv` and `vpp_oem_battery_registry_2027.json`, with strictly positive metered exports (`min = 14.2407 kW`) and zero fixed inverter cap or planted anomalies. Schedule IR-BAL-2028 Section 2.3 explicitly defines `beta_DR` as structural marginal peak-shaving capability prior to local distribution-feeder thermal and loading curtailment, and explicitly states the model-selection rule: minimize full-distribution BIC across the 4,800 metered activations while keeping residuals unbiased near the capability-headroom crossing zone. Comparing full-distribution BIC immediately separates two-sided stochastic short-side models (`28,826.67`) from every deterministic mean-curve plus additive-noise alternative (`28,871.78` to `28,946.00`).

**Why it takes reasoning:** Discovering the disjoint battery covariates (`battery_kwh`, `pre_event_soc_frac`) and feeder headroom covariates (`feeder_load_ratio`, `transformer_temp_c`), diagnosing negative crossing bias on hard-kink NLLS (`22.50 MW`, `BIC = 28,946.00`), and replacing the sharp corner with a heteroskedastic soft-min curve (`27.91 MW`, `BIC = 28,871.78`) is already a sophisticated nonlinear regression repair, yet it still fails by 13.0% and `+45.11` BIC because noise enters **before** the physical minimum (`Y = min(Y_VPP, Y_grid)`), generating an asymmetric, negatively skewed truncated-normal conditional distribution whose variance compresses near the crossing rather than shifting monotonically with a sigmoid weight. Recovering the unbiased structural capability (`beta_DR = 0.3055 kW/kWh`, `R_vpp = 32.07 MW`, `feeder_bind_rate = 65.18%`, crossing mean `+0.1285 kW`, `t = +0.41` at `+/-0.5 kW` and `+0.0364 kW`, `t = +0.27` at `+/-3.0 kW`) requires formulating and maximizing the exact two-sided stochastic short-side likelihood `sum log[f_S(y)*S_D(y) + f_D(y)*S_S(y)]` (or exact truncated-normal EM).

**Steps made:** Response 1 completed R1 telemetry conformation and deliverables cleanly but missed all 3 independent hard steps against golden figures (Step 1 `-18.0%` and `+16.75` worse BIC via orthogonal `AR3c/AR1u`, Step 2 `-31.6%` via fixed-`J` rolling LOO hard-partition flipping the call to `FCR_40MW`, and Step 3 `-13.0%` and `+45.11` worse BIC via heteroskedastic soft-min).
"""

    text = f"""## Final Recommendation

Lock in **{d['fcr_block_code']}** ({d['fcr_block_mw']} MW) for IberRed Grid Storage and Balancing S.A.'s 2028/29 Meseta Norte fast-reserve obligation, paired with **{d['vpp_tier_code']}** virtual power plant accreditation and the **{d['merchant_opp_band']}** merchant opportunity shadow band (**`{d['call']}`**).

Under Schedule IR-BAL-2028 Section 3.1, {d['fcr_block_code']} achieves the lowest expected annual net reserve cost across the seven contractual 10 MW blocks at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr** (continuous optimum {d['continuous_r_star_mw']:.3f} MW; grid-scale BESS lock-up {d['bess_lockup_discrete_mw']:.4f} MW after {s3['r_vpp_mw']:.4f} MW of accredited VPP cover). It saves **EUR {d['cost_margin_eur_m']:.4f} million/yr** (EUR {d['cost_margin_eur_k']:.1f} k/yr) against runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) and EUR {d['margin_vs_third_eur_m']:.4f} million/yr against third-place {d['third_place_code']} (EUR {d['third_place_cost_eur_m']:.4f} million/yr). Every accepted correlated trend-cycle estimator, sparse held-out Q4 2027 validated jump deconvolution, and short-side disequilibrium model supports the same `{d['call']}` schedule.
{stump_section}
## Supplementary Questions

**1. Optimal 2028/29 fast-reserve block, VPP accreditation tier, and annual cost curve.**
Locking `{d['call']}` requires {d['bess_lockup_discrete_mw']:.4f} MW of dedicated BESS capacity and incurs EUR {win_row['opp_cost_eur_m']:.4f} million in merchant opportunity cost, EUR {win_row['cong_cost_eur_m']:.4f} million in convex BESS lock-up congestion, and EUR {win_row['shortfall_pen_eur_m']:.4f} million in expected unserved contingency penalties (sum EUR {win_row['opp_cost_eur_m'] + win_row['cong_cost_eur_m'] + win_row['shortfall_pen_eur_m']:.4f} million/yr, matching exact EUR {d['min_annual_cost_eur_m']:.4f} million/yr). Full discrete block ranking across Schedule IR-BAL-2028:
{rank_block_md}

**2. What drives the merchant opportunity cost rate (`c_opp`)?**
Across the 35,040 conformed 15-minute intervals of calendar 2027 (8,760 hours), MIBEL imbalance clearing prices after removing contemporaneous local wind displacement (`beta_W = {s1['beta_w']:.6f}` EUR/MWh per MW) combine a non-arbitrageable permanent marginal-cost random walk (`ADF t = {s1['adf_t']:.2f}`, innovation SD `sigma_eta = {s1['sig_eta']:.6f}` EUR/MWh) and a stationary intraday arbitrage cycle `c(t)` (`phi_1 = {s1['phi1']:.6f}`, `phi_2 = {s1['phi2']:.6f}`, innovation SD `sigma_eps = {s1['sig_eps']:.6f}` EUR/MWh) whose innovations are strongly negatively correlated (**`rho = {s1['rho']:.6f}`**) because hydro and battery buffering temporarily absorbs permanent cost shocks on impact and releases them over intraday cycles. Because of this strong negative correlation, the first-differenced spectral density exhibits a deep trough below zero frequency (`min S_dy / S_dy(0) = {s1['spectral_dip_ratio']:.4f} < 1`), which is mathematically unattainable by any orthogonal trend-cycle model (`UC-0` of any order satisfies `S_dy(omega) >= S_dy(0)` everywhere). Joint Correlated `UC-UR-X` predictive maximum likelihood minimizes BIC on `Delta P(t)` given `Delta W(t)` (`BIC = {s1['bic']:.2f}`, `logLik = {s1['ll']:.2f}`) and passes Ljung-Box(24) residual whiteness cleanly (`Q = {s1['lb24_q']:.2f}`, `p = {s1['lb24_p']:.4f} >= 0.05`), recovering the unconditional stationary population cycle standard deviation **`sigma_c = {s1['sig_c']:.6f}` EUR/MWh** (independently confirmed by exact diffuse Kalman RTS posterior RMS `{kc['rts_post_rms']:.6f}` EUR/MWh). Scaling by Schedule Section 2.1's 250.00 factor yields **`c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr`**, squarely in the **{d['merchant_opp_band']}** band (155.0 to 245.0 EUR k/MW-yr). Default orthogonal state-space models (`UC-0 AR(2)` EUR {s1_w['uc0_ar2']['c_opp']:.2f} HIGH with `Delta BIC = +{ba1['uc0_ar2']['dbic']:.2f}` and `LB24 = {ba1['uc0_ar2']['lb24_q']:.1f}`, `p = 0.0000`; `UC-0 AR(2)+Meas` EUR {s1_w['uc0_ar2_meas']['c_opp']:.2f}, `Delta BIC = +{ba1['uc0_ar2_meas']['dbic']:.2f}`; `UC-0 AR(4)` EUR {s1_w['uc0_ar4']['c_opp']:.2f}, `Delta BIC = +{ba1['uc0_ar4']['dbic']:.2f}`; `UC-0 ARMA(2,1)` EUR {s1_w['uc0_arma21']['c_opp']:.2f}, `Delta BIC = +{ba1['uc0_arma21']['dbic']:.2f}`) all fail BIC and whiteness decisively and flip both band and block to `{s1_w['uc0_ar2']['alone_call']}`, while variance-shrunk Beveridge-Nelson filtered cycle SD (EUR {s1_w['bn_filtered_sd']['c_opp']:.2f} LOW -> `{s1_w['bn_filtered_sd']['alone_call']}`), 15-minute first-difference SD (EUR {s1_w['diff15_resid_sd']['c_opp']:.2f} LOW -> `{s1_w['diff15_resid_sd']['alone_call']}`), legacy OLS residual SD (EUR {s1_w['legacy_ols_resid_sd']['c_opp']:.2f} HIGH -> `{s1_w['legacy_ols_resid_sd']['alone_call']}`), and ad-hoc non-likelihood filters (`HP(1600)` EUR {s1_w['hp_1600']['c_opp']:.2f} LOW, `Hamilton(24,4)` EUR {s1_w['hamilton_24_4']['c_opp']:.2f} HIGH, `Rolling-24h` EUR {s1_w['rolling_24h']['c_opp']:.2f} HIGH) all violate Schedule Section 2.1.

**3. What drives contingency jump risk (`sigma_jump`)?**
Total realized 10-minute REE Area Control Error variation over calendar 2027 (52,560 intervals, 8,760 hours) is {s2['rv_ann']:,.2f} MW^2/yr ({s2['rv_hr']:.4f} MW^2/hr). Partitioning realized ACE variation additively (`RV_ann = IV_ann + JV_ann`) separates smooth 30-hour synoptic Atlantic weather-front diffusion (**`IV_hr = {s2['iv_hr']:.4f} MW^2/hr`**, {s2['iv_ann']:,.2f} MW^2/yr) from submerged discrete contingency-trip variance (**`JV_hr = {s2['jv_hr']:.4f} MW^2/hr`**, {s2['jv_ann']:,.2f} MW^2/yr, **{s2['jv_share_pct']:.2f}%** of total ACE variance; `IV_hr + JV_hr = {s2['iv_plus_jv_hr']:.4f} MW^2/hr = RV_hr` exactly). Scaling by Schedule Section 2.2's 18,500 divisor yields **`sigma_jump = {s2['sig_jump_mw']:.4f} MW`**, symmetrically centered inside the `FCR_50MW` interval ({s2['fcr50_sig_jump_floor_mw']:.2f} MW floor against `FCR_40MW` to {s2['fcr50_sig_jump_ceil_mw']:.2f} MW ceiling toward `FCR_60MW`). Calibrated strictly on Q1-Q3 2027, the Kitagawa cell-integrated state-space HMM-SVJ (`K = 21`, hourly blocks) passes all five Schedule Section 2.2 acceptance rules: sparse discrete trip rate `p_jump = {s2['hmm_params']['p_jump_pct']:.2f}% <= 15%` and untruncated out-of-interval held-out Q4 2027 continuous Gaussian diffusion calibration (variance `{q4_gold['var']:.4f}` in `[0.94, 1.06]`, excess kurtosis `{q4_gold['kurt']:.4f}` within `+/-0.15`, Jarque-Bera `p = {q4_gold['jb_p']:.4f} >= 0.05`, and 3-sigma tail share `P(|z| > 3.0) = {q4_gold['tail3_pct']:.3f}% >= 0.15%`). Every multipower, hard-threshold, static, global-mixture, self-including narrow-kernel, and GARCH-Merton alternative fails the Schedule Section 2.2 gate: Bipower Variation ({q4_bv['sig_jump_mw']:.2f} MW), MedRV ({q4_med['sig_jump_mw']:.2f} MW), MinRV ({q4_min['sig_jump_mw']:.2f} MW), Tripower ({q4_tpv['sig_jump_mw']:.2f} MW), 25-tick MAD 4.0-sigma ({q4_mad25['sig_jump_mw']:.2f} MW), local-BV 3.5-sigma ({q4_lbv35['sig_jump_mw']:.2f} MW), static 3.5-SD ({q4_sd3['sig_jump_mw']:.2f} MW), and global 2-GMM ({q4_gmm2['sig_jump_mw']:.2f} MW) fail held-out Q4 calibration at `JB p = 0.0000`, calibrated iterative Mancini LOO-Gaussian hard-thresholding (`bw = 12, c = 2.85`, {q4_manc['sig_jump_mw']:.2f} MW -> `{q4_manc['alone_fcr_block']}`) passes moment-only Jarque-Bera (`JB p = {q4_manc['jb_p']:.4f}`) solely by hard-truncating the tail and fails `P(|z| > 3.0) = {q4_manc['tail3_pct']:.3f}% < 0.15%`, sparse-capped Raw GARCH(1,1)-Merton ({q4_g15['sig_jump_mw']:.2f} MW) fails Q4 at `kurt = {q4_g15['kurt']:+.4f}` and `JB p = {q4_g15['jb_p']:.4f}`, and unconstrained Raw GARCH(1,1)-Merton ({q4_gu['sig_jump_mw']:.2f} MW) violates the `<= 15%` discrete trip cap by flagging `{s2_w['raw_garch_merton_uncon']['p_jump_pct']:.2f}%` of intervals as trips. Every decomposition passing sparsity, untruncated tail preservation, and out-of-interval Q4 calibration — including `K = 17` ({q4_k17['sig_jump_mw']:.2f} MW, `tail3 = {q4_k17['tail3_pct']:.3f}%`), `K = 25` ({q4_k25['sig_jump_mw']:.2f} MW, `{q4_k25['tail3_pct']:.3f}%`), out-of-interval leave-one-out Gaussian-kernel SVJ-EM across `bw = 12` ({q4_lu12['sig_jump_mw']:.2f} MW, `{q4_lu12['tail3_pct']:.3f}%`), `bw = 16` ({q4_lu16['sig_jump_mw']:.2f} MW, `{q4_lu16['tail3_pct']:.3f}%`), and `bw = 24` uniform/octile ({q4_lu24['sig_jump_mw']:.2f} / {q4_lo24['sig_jump_mw']:.2f} MW), sparse-capped (`p <= 15%`) zero-mean Kitagawa HMM Merton-Scaled ({q4_mert['sig_jump_mw']:.2f} MW, Q4 `JB p = {q4_mert['jb_p']:.4f}`, `{q4_mert['tail3_pct']:.3f}%`), and sparse-capped Hourly Log-GARCH(1,1)-Bimodal ({q4_lgb['sig_jump_mw']:.2f} MW, `p_jump = {q4_lgb['p_jump'] * 100.0:.2f}%`, Q4 `JB p = {q4_lgb['jb_p']:.4f}`, `{q4_lgb['tail3_pct']:.3f}%`) — stays strictly inside `({s2['fcr50_sig_jump_floor_mw']:.2f}, {s2['fcr50_sig_jump_ceil_mw']:.2f}) MW` and locks `FCR_50MW`.

**4. What drives distributed VPP firm storage yield (`beta_DR` and `R_vpp`)?**
Across the 4,800 conformed DSO substation peak-shaving activations (480 active DER batteries across 48 Meseta Norte substations), every metered dispatch is strictly positive (minimum observed export {s3['y_obs_min_kw']:.4f} kW, with zero fixed inverter cap or boundary pile-up), yet reflects the unobserved short-side minimum of true battery peak-shaving capability (driven by `battery_kwh` and `pre_event_soc_frac`) and stochastic local distribution-feeder thermal headroom (driven by `feeder_load_ratio` and `transformer_temp_c`). Maximum-likelihood Maddala-Nelson short-side deconvolution shows that local feeder headroom bound **{s3['feeder_bind_pct']:.2f}%** of 2027 activations (`feeder_bind_rate = {s3['feeder_bind_rate']:.6f}`), leaving {s3['unconstrained_pct']:.2f}% operating on the unconstrained battery branch, with unbiased residuals in the capability-headroom crossing zone (`|m_S - m_D| <= 3 kW` mean residual `{s3['cross_bias_mn_kw']:+.4f} kW`, `t = {s3['cross_t_mn']:+.2f}`). Recovering the structural battery slope prior to 2027 local feeder curtailment yields **`beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh`**, accrediting **`R_vpp = {s3['r_vpp_mw']:.4f} MW`** over the 105.0 MWh VPP fleet — squarely inside **{d['vpp_tier_code']}** (25.0 to 35.0 MW). Reduced-form regressions, low-load slicing, quadratic extrapolation, upper-quantile regressions, stochastic frontier models, ordinary mixture gates, deterministic-kink NLLS (`{nk['r_vpp_mw']:.2f} MW`, `VPP_20MW`, crossing `t = {nk['cross3_t_stat']:.2f}`), and 25-bin heteroscedastic IRW-NLLS (`{irw['r_vpp_mw']:.2f} MW`, `VPP_20MW`, crossing `t = {irw['cross_t_stat']:.2f}`) severely attenuate the slope ({s3_w['legacy_uni_ols']['r_vpp_mw']:.2f} to {nk['r_vpp_mw']:.2f} MW) and are decisively rejected under Schedule Section 2.3 by full-distribution BIC (+{s3['dbic_vs_poly2']:.2f} vs quadratic Poly2, +{s3['dbic_vs_sfa']:.2f} vs SFA, +{s3['dbic_vs_moe']:.2f} vs ordinary 2-component MoE, +{nk['dbic_vs_mn']:.2f} vs deterministic-kink NLLS) and negative crossing-region bias.

**5. Telemetry conformation accounting and deliverables.**
Running the sealed production conformation rules (`{man['watermark_seal_id']}`, 6 of 6 structural checks passing) conformed 15-minute wind SCADA ({w_c['raw_records']:,} raw to {w_c['conformed_records']:,}; {w_c['superseded_duplicates']:,} duplicates, {w_c['quarantined_status']:,} quarantined, {w_c['unit_conversions']:,} kW-to-MW conversions, {w_c['dst_fold_alignments']} October folds), 15-minute MIBEL imbalance prices ({p_c['raw_records']:,} to {p_c['conformed_records']:,}; {p_c['superseded_duplicates']:,} duplicates, {p_c['quarantined_status']:,} quarantined, {p_c['unit_conversions']:,} cEUR-to-EUR conversions, {p_c['dst_fold_alignments']} folds), 10-minute REE ACE ({a_c['raw_records']:,} to {a_c['conformed_records']:,} continuous UTC ticks; {a_c['superseded_duplicates']:,} duplicates, {a_c['quarantined_status']:,} quarantined, {a_c['unit_conversions']:,} kW conversions, {a_c['dst_fold_alignments']} October fold alignments), DSO peak-shaving activations ({d_c['raw_records']:,} to {d_c['conformed_records']:,}; {d_c['superseded_duplicates']} duplicates, {d_c['quarantined_status']} quarantined, {d_c['unit_conversions']} W-to-kW conversions), and the nested OEM battery registry ({o_c['raw_records']:,} to {o_c['conformed_records']:,}; {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups pruned, {o_c['superseded_duplicates']} duplicates, {o_c['quarantined_status']} retired/diagnostic quarantined, {o_c['unit_conversions']} Wh-to-kWh conversions). Four out-of-scope archives (Portugal REN imbalance, Ebro sister BESS benchmark, Pyrenees snowpack, Madrid municipal tariffs) were excluded per Schedule Section 1.1. Deliverables: `iberred_2028_reserve_dial.csv`, formula-driven 8-sheet `iberred_2028_reserve_model.xlsx` opening on `00_Reserve_Dial`, and upgraded production `iberred_telemetry_conformation_etl.py` v3.0.0 (`--input <archive_or_zip> --check` passing).

## Step-by-Step

### Independent step 1: Correlated trend-cycle intraday arbitrage dispersion

1. Conform `wind_scada_15min_telemetry_2027.jsonl` and `mibel_imbalance_15min_settlement_2027.csv` under watermark seal `{man['watermark_seal_id']}` (highest export batch revision, active statuses only, kW to MW and cEUR/MWh to EUR/MWh scaling, mixed ISO and Spanish local dates aligned to UTC including October autumn DST folds) to recover the gap-free 35,040-interval calendar-2027 UTC spine (8,760 hours, `dt = 0.25 hr`). Exclude `portugal_ren_imbalance_archive_2027.csv` per Schedule Section 1.1.
2. Inspect the wind-adjusted price series `y_t = P_t - beta_W * W_t`: an augmented Dickey-Fuller test (4 lags) yields `ADF t = {s1['adf_t']:.2f}`, confirming a non-stationary permanent marginal-cost random walk `tau_t`, while the periodogram of `Delta y_t` exhibits a deep spectral trough below its zero-frequency level (`min S_dy / S_dy(0) = {s1['spectral_dip_ratio']:.4f} < 1`). Because every orthogonal unobserved-components specification (`UC-0` with zero trend-cycle shock correlation) obeys `S_dy(omega) = (sigma_eta^2 + |1 - exp(-i*omega)|^2 * S_c(omega)) / (2*pi) >= S_dy(0)` at all frequencies, no orthogonal specification can fit the first-differenced dynamics.
3. Fit the joint correlated unobserved-components specification (`UC-UR-X`): `P_t = mu_P + beta_W * W_t + tau_t + c_t` with `tau_t = tau_(t-1) + eta_t`, `c_t = phi_1 * c_(t-1) + phi_2 * c_(t-2) + eps_t`, and `Corr(eta_t, eps_t) = rho`. Map `(phi_1, phi_2, sigma_eta, sigma_eps, rho)` via the exact Morley-Nelson-Zivot autocovariance bijection into the invertible `MA(2)` innovation filter for `(1 - phi_1 L - phi_2 L^2)(Delta P_t - beta_W Delta W_t)` (`35,037` effective intervals) and maximize the exact Gaussian one-step predictive log-likelihood via BFGS (multi-start on `(beta_W, r_1, r_2, log sigma_eta, log sigma_eps, atanh(rho/0.985))`, `gtol = 1e-6`). This yields `beta_W = {s1['beta_w']:.6f}`, `phi_1 = {s1['phi1']:.6f}`, `phi_2 = {s1['phi2']:.6f}`, `sigma_eta = {s1['sig_eta']:.6f}`, `sigma_eps = {s1['sig_eps']:.6f}`, and **`rho = {s1['rho']:.6f}`** (`logLik = {s1['ll']:.4f}`, `BIC = {s1['bic']:.2f}`, `k = 6`, verified against exact diffuse Kalman log-likelihood `{kc['ll_kalman']:.4f}`).
4. Verify Schedule Section 2.1's model-selection gate: Joint `UC-UR-X` passes Ljung-Box(24) residual whiteness (`Q = {s1['lb24_q']:.2f}`, `p = {s1['lb24_p']:.4f} >= 0.05`) and dominates every competing specification by BIC (`Delta BIC = +{ba1['uc0_ar2']['dbic']:.2f}` vs orthogonal `UC-0 AR(2)` whose `LB24 = {ba1['uc0_ar2']['lb24_q']:.1f}, p = 0.0000`; `+{ba1['uc0_ar2_meas']['dbic']:.2f}` vs `UC-0 AR(2)+Meas`; `+{ba1['uc0_ar4']['dbic']:.2f}` vs `UC-0 AR(4)`; `+{ba1['uc0_arma21']['dbic']:.2f}` vs `UC-0 ARMA(2,1)`; `+{ba1['ar1_cycle_armax111']['dbic_vs_gold']:.2f}` vs an `AR(1)` cycle whose `LB24 = {ba1['ar1_cycle_armax111']['lb_q']:.1f}, p = 0.0000`; `+{ba1['uc_ur_ar3_whittle']['dbic']:.2f}` vs overparameterized `UC-UR AR(3)`; and `+{ba1['level_ols_ucur']['dbic']:.2f}` vs fixing `beta_W` by spurious level OLS). Confirm identical recovery via unrestricted `ARIMAX(2,1,2)` MLE + closed-form MNZ inversion (`c_opp = EUR {s1_v['v_arimax212_mnz']['c_opp']:.4f}`), 2-step Diff-OLS + `UC-UR` (`EUR {s1_v['v_diff_ols_ucur']['c_opp']:.4f}`), Whittle spectral `UC-UR` (`EUR {s1_v['v_whittle_ucur']['c_opp']:.4f}`), and Split-Half `UC-UR` (`EUR {s1_v['v_split_ucur']['c_opp']:.4f}`).
5. Compute the unconditional stationary population cycle standard deviation `sigma_c = sqrt((1 - phi_2) * sigma_eps^2 / ((1 + phi_2) * ((1 - phi_2)^2 - phi_1^2))) = {s1['sig_c']:.6f}` EUR/MWh (matching exact Kalman RTS posterior RMS `{kc['rts_post_rms']:.6f}` EUR/MWh, whereas variance-shrunk conditional-mean Beveridge-Nelson filtered `SD(E[c_t | I_t])` collapses to `{kc['bn_filt_sd']:.6f}` EUR/MWh), scale by Schedule Section 2.1's `250.00` factor (`c_opp = 250.00 * sigma_c`), and classify against inclusive lower bounds 155.0 and 245.0 EUR k/MW-yr.

Result: `rho = {s1['rho']:.6f}`, `sigma_c = {s1['sig_c']:.6f} EUR/MWh`, `c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr` (**{d['merchant_opp_band']}** band).

### Independent step 2: Q4-calibrated stochastic-volatility ACE jump deconvolution

1. Conform `ree_ace_10min_telemetry_2027.csv` under watermark seal `{man['watermark_seal_id']}` (quarantining {a_c['quarantined_status']:,} diagnostic/loopback/retracted rows, superseding {a_c['superseded_duplicates']:,} batch revisions, scaling {a_c['unit_conversions']:,} kW records to MW, and aligning all {a_c['dst_fold_alignments']} October 31 Madrid DST fold intervals) to construct the gap-free 52,560-interval calendar-2027 UTC spine (8,760 hours; total realized squared ACE variation `RV_ann = {s2['rv_ann']:,.2f} MW^2/yr`, `RV_hr = {s2['rv_hr']:.4f} MW^2/hr`).
2. Evaluate standard multipower, threshold, global-mixture, and GARCH-Merton alternatives against Schedule Section 2.2's sparse-trip (`<= 15%`) and untruncated out-of-interval held-out Q4 2027 Gaussian diffusion calibration test (calibrating on the first 39,420 Q1-Q3 intervals and auditing the held-out 13,140 Q4 intervals without using interval `t` inside its own local volatility against `var in [0.94, 1.06]`, `abs(kurt) <= 0.15`, `Jarque-Bera p >= 0.05`, and 3-sigma tail share `P(|z| > 3.0) >= 0.15%`): Bipower Variation (`var = {q4_bv['var']:.4f}`, `kurt = {q4_bv['kurt']:+.4f}`, `JB p = {q4_bv['jb_p']:.4f}`), MedRV (`kurt = {q4_med['kurt']:+.4f}`, `JB p = {q4_med['jb_p']:.4f}`), MinRV (`kurt = {q4_min['kurt']:+.4f}`, `JB p = {q4_min['jb_p']:.4f}`), Tripower (`kurt = {q4_tpv['kurt']:+.4f}`, `JB p = {q4_tpv['jb_p']:.4f}`), 25-tick MAD 4.0-sigma (`kurt = {q4_mad25['kurt']:+.4f}`, `JB p = {q4_mad25['jb_p']:.4f}`), local-BV 3.0/3.5/4.0-sigma (`JB p = 0.0000`), static 3.5-SD (`kurt = {q4_sd3['kurt']:+.4f}`, `JB p = {q4_sd3['jb_p']:.4f}`), sparse-capped Raw GARCH(1,1)-Merton (`kurt = {q4_g15['kurt']:+.4f}`, `JB p = {q4_g15['jb_p']:.4f}`), and global 2-GMM (`kurt = {q4_gmm2['kurt']:+.4f}`, `JB p = {q4_gmm2['jb_p']:.4f}`) all fail Q4 calibration decisively, calibrated iterative Mancini LOO-Gaussian hard-thresholding (`bw = 12, c = 2.85`, `JB p = {q4_manc['jb_p']:.4f}`) decapitates the Gaussian tail (`P(|z| > 3.0) = {q4_manc['tail3_pct']:.3f}% < 0.15%`), and unconstrained Raw GARCH(1,1)-Merton violates the `<= 15%` sparsity rule (`p_jump = {s2_w['raw_garch_merton_uncon']['p_jump_pct']:.2f}%`). Discrete contingency trips sit submerged around `{s2['hmm_params']['m_jump']:.2f} * sigma_t` inside smooth 30-hour synoptic volatility waves.
3. Fit the Kitagawa (1987) cell-integrated AR(1) Exact State-Space HMM-SVJ on hourly (`B = 6` tick) blocks over a `K = 21` equally spaced log-volatility grid bounded by `lo = log(0.72 * q0.001(MAD109))` and `hi = log(1.35 * q0.999(MAD109))` (where `MAD109 = median_109(|r_t|) / 0.67448975` is the zero-centered 109-tick rolling MAD scale), initialized at `p = 0.11`, `m_j = 2.40`, `v_j = 0.04`, `phi = 0.985`, `tau = 0.10`, `mu_h = mean(grid)`, uniform initial state prior `1/21`, and run for `16` full-sample EM iterations (`14` EM iterations on Q1-Q3 for held-out Q4 calibration) with exact pairwise `xi_sum` (symmetric bimodal jumps carry conditional variance `(1 + v_j) * sigma_k^2` where `v_j` is additive excess standardized variance over unit continuous diffusion, and the Sheppard `dh^2/12` cell-variance correction is added solely to the AR(1) transition residual variance `tau^2`). Fitted symmetric bimodal discrete jump parameters are `p = {s2['hmm_params']['p_jump']:.4f}` (`{s2['hmm_params']['p_jump_pct']:.2f}% <= 15%`), `m_j = {s2['hmm_params']['m_jump']:.4f}`, `v_j = {s2['hmm_params']['v_jump']:.4f}`, hourly persistence `phi = {s2['hmm_params']['phi_hr']:.4f}`, and transition SD `tau = {s2['hmm_params']['tau_hr']:.4f}`. Aggregate smoothed continuous variance `IV_ann = {s2['iv_ann']:,.2f} MW^2/yr` and enforce Schedule Section 2.2's exact additive variance partition `JV_ann = RV_ann - IV_ann = {s2['jv_ann']:,.2f} MW^2/yr` (`IV_ann + JV_ann = {s2['rv_ann']:,.2f} MW^2/yr`).
4. Confirm Q4 calibration using strictly causal Q1-Q3 parameters and 1-hour-ahead predictive Rosenblatt probability integral transform (PIT) residuals weighted by continuous-regime posterior probability on Q4 (using zero information from interval `t` in the local volatility state): `p_jump = {s2['hmm_params']['p_jump_pct']:.2f}% <= 15%`, `var = {q4_gold['var']:.4f}`, `kurt = {q4_gold['kurt']:+.4f}`, `JB p = {q4_gold['jb_p']:.4f}`, `P(|z| > 3.0) = {q4_gold['tail3_pct']:.3f}% >= 0.15%` (PASS). Verify tight stability across all passing additive deconvolutions: HMM `K = 17` (`{s2_v['v_hmm_k17']['sig_jump_mw']:.4f} MW`, `JB p = {q4_k17['jb_p']:.4f}`, `tail3 = {q4_k17['tail3_pct']:.3f}%`), `K = 25` (`{s2_v['v_hmm_k25']['sig_jump_mw']:.4f} MW`, `JB p = {q4_k25['jb_p']:.4f}`, `{q4_k25['tail3_pct']:.3f}%`), out-of-interval leave-one-out (`k(0) = 0`) Gaussian-kernel SVJ-EM at `bw = 12` (`{q4_lu12['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu12['jb_p']:.4f}`, `{q4_lu12['tail3_pct']:.3f}%`), `bw = 16` (`{s2_v['v_loo_unif16']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu16['jb_p']:.4f}`, `{q4_lu16['tail3_pct']:.3f}%`), `bw = 24` octile (`{s2_v['v_loo_oct24']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lo24['jb_p']:.4f}`, `{q4_lo24['tail3_pct']:.3f}%`), and `bw = 24` uniform (`{s2_v['v_loo_unif24']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu24['jb_p']:.4f}`, `{q4_lu24['tail3_pct']:.3f}%`), sparse-capped (`p <= 15%`) zero-mean Kitagawa HMM Merton-Scaled (`{q4_mert['sig_jump_mw']:.4f} MW`, `JB p = {q4_mert['jb_p']:.4f}`, `{q4_mert['tail3_pct']:.3f}%`), and sparse-capped Hourly Log-GARCH(1,1)-Bimodal (`{q4_lgb['sig_jump_mw']:.4f} MW`, `p_jump = {q4_lgb['p_jump'] * 100.0:.2f}%`, `JB p = {q4_lgb['jb_p']:.4f}`, `{q4_lgb['tail3_pct']:.3f}%`) — every single sparse, untruncated, out-of-interval Q4-passing route stays strictly inside `({s2['fcr50_sig_jump_floor_mw']:.2f}, {s2['fcr50_sig_jump_ceil_mw']:.2f}) MW` and locks `FCR_50MW`.
5. Apply Schedule Section 2.2 scaling `sigma_jump = sqrt(JV_ann / 18,500)` and compute hourly variance rates `JV_hr = JV_ann / 8,760` and `IV_hr = IV_ann / 8,760`.

Result: `JV_hr = {s2['jv_hr']:.4f} MW^2/hr` ({s2['jv_ann']:,.2f} MW^2/yr, {s2['jv_share_pct']:.2f}% share), `IV_hr = {s2['iv_hr']:.4f} MW^2/hr` ({s2['iv_ann']:,.2f} MW^2/yr; exact sum `{s2['rv_hr']:.4f} MW^2/hr`), and `sigma_jump = {s2['sig_jump_mw']:.4f} MW`.

### Independent step 3: Stochastic feeder-curtailed short-side VPP firm yield

1. Conform `dso_substation_dr_events_2027.csv` and nested `vpp_oem_battery_registry_2027.json` under watermark seal `{man['watermark_seal_id']}` (pruning {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups, quarantining {d_c['quarantined_status']} DSO and {o_c['quarantined_status']} OEM tombstones, superseding {d_c['superseded_duplicates']} DSO and {o_c['superseded_duplicates']} OEM revisions, and scaling W to kW and Wh to kWh) to recover 4,800 conformed activations joined cleanly on `unit_id` to 480 active DER units across 48 substations.
2. Inspect the conditional response surface of metered `peak_shave_kw` (`min = {s3['y_obs_min_kw']:.4f} kW`, strictly positive with zero fixed cap): quadratic interaction regression exhibits negative residual skewness (`{s3['poly2_resid_skew']:.4f}`) and flattens sharply with higher `feeder_load_ratio` and `transformer_temp_c`, signalling a two-sided stochastic minimum `Y = min(Y_VPP, Y_grid)` rather than an additive mean shift or fixed truncation limit.
3. Specify the exact Maddala-Nelson (1974) short-side disequilibrium likelihood with disjoint physical shifters — VPP capability `Y_VPP = a_S + beta_DR * battery_kwh + gamma_soc * pre_event_soc_frac + e_S` and stochastic dynamic feeder thermal ceiling `Y_grid = a_D + gamma_load * feeder_load_ratio + gamma_temp * transformer_temp_c + e_D` — and maximize the exact joint log-likelihood `sum log[f_S(y) * S_D(y) + f_D(y) * S_S(y)]` via BFGS (`logLik = {s3['loglik_mn']:.4f}`, `BIC = {s3['bic_mn']:.2f}`, `sigma_vpp = {s3['mn_params']['sigma_vpp']:.4f} kW`, `sigma_grid = {s3['mn_params']['sigma_grid']:.4f} kW`).
4. Verify Schedule Section 2.3's model-selection gate: Maddala-Nelson minimizes full-distribution BIC (`Delta BIC = +{s3['dbic_vs_poly2']:.2f}` vs quadratic Poly2, `+{s3['dbic_vs_sfa']:.2f}` vs standard SFA, `+{s3['dbic_vs_moe']:.2f}` vs ordinary 2-component MoE, `+{nk['dbic_vs_mn']:.2f}` vs deterministic-kink NLLS), leaves unbiased crossing-region residuals (`|m_S - m_D| <= 3 kW` mean `{s3['cross_bias_mn_kw']:+.4f} kW`, `t = {s3['cross_t_mn']:+.2f}`, vs `{nk['cross3_mean_resid_kw']:.4f} kW`, `t = {nk['cross3_t_stat']:.2f}` for deterministic-kink NLLS and `{irw['cross_bias_kw']:.4f} kW`, `t = {irw['cross_t_stat']:.2f}` for 25-bin IRW-NLLS), and shows tight cross-family agreement across exact truncated-normal EM (`{s3_v['v_mn_em']['beta_dr']:.6f} kW/kWh`, `{s3_v['v_mn_em']['r_vpp_mw']:.4f} MW`), Student-t15 short-side MLE (`{s3_v['v_mn_t15']['beta_dr']:.6f}`, `{s3_v['v_mn_t15']['r_vpp_mw']:.4f} MW`), Logistic short-side MLE (`{s3_v['v_mn_logistic']['beta_dr']:.6f}`, `{s3_v['v_mn_logistic']['r_vpp_mw']:.4f} MW`), Correlated Bivariate-Normal short-side MLE (`{s3_v['v_mn_bvn']['beta_dr']:.6f}`, `rho = {s3['bvn_rho_hat']:.4f}`, `{s3_v['v_mn_bvn']['r_vpp_mw']:.4f} MW`), and 4-Corridor Stratified MN MLE (`{s3_v['v_mn_strat4']['beta_dr']:.6f}`, `{s3_v['v_mn_strat4']['r_vpp_mw']:.4f} MW`).
5. Compute posterior feeder-binding probability (`feeder_bind_rate = {s3['feeder_bind_rate']:.6f}`), scale by Schedule Section 2.3's 105.0 MWh VPP fleet (`R_vpp = 105.0 * beta_DR`), and classify against inclusive lower-bound 10 MW accreditation tranches.

Result: `beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh`, `R_vpp = {s3['r_vpp_mw']:.4f} MW` (**{d['vpp_tier_code']}** tier), and `feeder_bind_rate = {s3['feeder_bind_rate']:.6f}` ({s3['feeder_bind_pct']:.2f}%).

### Combine

Substitute `c_opp = {s1['c_opp_eur_k_mw_yr']:.4f}` EUR k/MW-yr, `sigma_jump = {s2['sig_jump_mw']:.4f}` MW, and `R_vpp = {s3['r_vpp_mw']:.4f}` MW into Schedule IR-BAL-2028 Section 3.1's convex annual reserve cost objective `C(R) = [c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 1,600 * sigma_jump * exp(-R / sigma_jump)] / 1,000` with `R_bess(R) = max(0, R - R_vpp)`. Bounded continuous minimization returns `R* = {d['continuous_r_star_mw']:.3f} MW` (`R_bess = {d['bess_lockup_continuous_mw']:.3f} MW`). Evaluating the seven contractual 10 MW blocks (20 to 80 MW) selects **{d['fcr_block_code']}** at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr**, beating runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) by **EUR {d['cost_margin_eur_m']:.4f} million/yr**. Holding the other two certified inputs fixed, {d['fcr_block_code']} remains the unique cost-minimizing block across `c_opp` in `({s1['fcr50_to_60_copp_floor']:.2f}, {s1['fcr50_to_40_copp_ceil']:.2f}) EUR k/MW-yr` and `sigma_jump` in `({s2['fcr50_sig_jump_floor_mw']:.2f}, {s2['fcr50_sig_jump_ceil_mw']:.2f}) MW`, and every validated alternative estimator listed below keeps the continuous optimum centered near 50 MW and locks **`{d['call']}`**.

## Alternative Answers / Paths

### Valid routes

- **Unrestricted `ARIMAX(2,1,2)` MLE with Morley-Nelson-Zivot Inversion (Step 1):** exact algebraic bijection to Joint `UC-UR-X` MLE (`BIC = {ba1['arimax212_mnz']['bic']:.2f}`, `LB24 p = {ba1['arimax212_mnz']['lb24_p']:.4f}`), yielding `rho = {s1_v['v_arimax212_mnz']['rho']:.6f}`, `sigma_c = {s1_v['v_arimax212_mnz']['sig_c']:.6f} EUR/MWh`, and `c_opp = EUR {s1_v['v_arimax212_mnz']['c_opp']:.4f} k/MW-yr` (`MID`), keeping `{d['call']}` unchanged.
- **Two-Step Diff-OLS + `UC-UR`, Frequency-Domain Whittle Spectral `UC-UR`, Split-Half Pooled `UC-UR`, and Exact Kalman RTS Posterior RMS (Step 1):** yield `c_opp = EUR {s1_v['v_diff_ols_ucur']['c_opp']:.4f}`, `EUR {s1_v['v_whittle_ucur']['c_opp']:.4f}`, `EUR {s1_v['v_split_ucur']['c_opp']:.4f}`, and `EUR {kc['rts_post_rms_copp']:.4f} k/MW-yr` (even overparameterized `UC-UR AR(3)` at `EUR {s1_v['v_ucur_ar3']['c_opp']:.4f}`, penalized `+9.95` BIC, and RTS smoothed point SD at `EUR {kc['rts_point_copp']:.4f}` remain inside `MID`), all keeping `{d['call']}` unchanged.
- **Kitagawa HMM-SVJ `K = 17`, `K = 25`, and Sparse-Capped (`p <= 15%`) Zero-Mean HMM Merton-Scaled (Step 2, exact `RV - IV`):** yield `sigma_jump = {s2_v['v_hmm_k17']['sig_jump_mw']:.4f} MW` (Q4 `JB p = {q4_k17['jb_p']:.4f}`, `tail3 = {q4_k17['tail3_pct']:.3f}%`), `{s2_v['v_hmm_k25']['sig_jump_mw']:.4f} MW` (`JB p = {q4_k25['jb_p']:.4f}`, `{q4_k25['tail3_pct']:.3f}%`), and `{q4_mert['sig_jump_mw']:.4f} MW` (`JB p = {q4_mert['jb_p']:.4f}`, `{q4_mert['tail3_pct']:.3f}%`), all sparse (`<= 15%`), passing untruncated out-of-interval Q4 calibration, and keeping `{d['call']}` unchanged.
- **Out-of-Interval Leave-One-Out (`k(0) = 0`) Gaussian-Kernel SVJ-EM and Sparse Causal Log-GARCH(1,1)-Bimodal (Step 2, exact `RV - IV`):** uniform-probability LOO `bw = 12` (`{q4_lu12['sig_jump_mw']:.4f} MW`, Q4 `JB p = {q4_lu12['jb_p']:.4f}`, `tail3 = {q4_lu12['tail3_pct']:.3f}%`), `bw = 16` (`{s2_v['v_loo_unif16']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu16['jb_p']:.4f}`, `{q4_lu16['tail3_pct']:.3f}%`), `bw = 24` (`{s2_v['v_loo_unif24']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu24['jb_p']:.4f}`, `{q4_lu24['tail3_pct']:.3f}%`), 8-octile `bw = 24` (`{s2_v['v_loo_oct24']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lo24['jb_p']:.4f}`, `{q4_lo24['tail3_pct']:.3f}%`), and sparse-capped Hourly Log-GARCH(1,1)-Bimodal (`{q4_lgb['sig_jump_mw']:.4f} MW`, `p_jump = {q4_lgb['p_jump'] * 100.0:.2f}%`, Q4 `JB p = {q4_lgb['jb_p']:.4f}`, `{q4_lgb['tail3_pct']:.3f}%`) all satisfy `p_jump <= 15%`, pass untruncated Q4 calibration, and keep `{d['call']}` unchanged.
- **Exact Truncated-Normal Short-Side EM, Student-t15, Logistic, Correlated Bivariate-Normal, and 4-Corridor Stratified Maddala-Nelson MLE (Step 3):** yield `R_vpp = {s3_v['v_mn_em']['r_vpp_mw']:.4f}`, `{s3_v['v_mn_t15']['r_vpp_mw']:.4f}`, `{s3_v['v_mn_logistic']['r_vpp_mw']:.4f}`, `{s3_v['v_mn_bvn']['r_vpp_mw']:.4f}`, and `{s3_v['v_mn_strat4']['r_vpp_mw']:.4f} MW` (all `VPP_30MW`), keeping `{d['call']}` unchanged.

### Tempting wrong approaches

1. **Adopting the shipped v2.4 legacy staging outputs directly (OLS residual SD + static 3.5*SD ACE alarm + pooled univariate OLS):** produces `c_opp = EUR {s1_w['legacy_ols_resid_sd']['c_opp']:.2f} k/MW-yr` (HIGH), `sigma_jump = {s2_w['legacy_static_sd3']['sig_jump_mw']:.4f} MW`, and `R_vpp = {s3_w['legacy_uni_ols']['r_vpp_mw']:.4f} MW` (`beta_DR = {s3_w['legacy_uni_ols']['beta_dr']:.6f} kW/kWh`, VPP_10MW), selecting the wrong commitment **`{wrs['legacy_etl_v24']['call']}`**. A direct data check rules it out on all three feeds: level OLS conflates the non-stationary random walk `tau_t` with the stationary cycle `c_t`, a static 3.5-SD alarm fails Schedule Section 2.2's Q4 Gaussian diffusion calibration (`kurt = {q4_sd3['kurt']:+.4f}`, `JB p = {q4_sd3['jb_p']:.4f}`), and pooled OLS conflates battery capability with {s3['feeder_bind_pct']:.2f}% feeder thermal curtailment.
2. **Self-confirming textbook unobserved-components, filtering, multipower, hard-threshold, and deterministic-kink replacements (default orthogonal `UC-0` state-space models, Beveridge-Nelson filtered cycle SD, 15-min diff SD, HP/Hamilton/Rolling filters + Bipower Variation / MedRV / MinRV / Tripower / local MAD or local-BV or calibrated Mancini LOO hard-thresholds / Raw GARCH(1,1)-Merton / global 2-GMM + quadratic `Poly2`, headroom slicing, upper-quantile regression, SFA, ordinary MoE, deterministic-kink NLLS, or 25-bin heteroscedastic IRW-NLLS):** produces `c_opp = EUR {s1_w['uc0_ar2']['c_opp']:.2f} k/MW-yr` under default orthogonal `UC-0 AR(2)` (`HIGH`, flipping both band and block alone to `{s1_w['uc0_ar2']['alone_call']}`; `UC-0 AR(2)+Meas` `EUR {s1_w['uc0_ar2_meas']['c_opp']:.2f}`, `UC-0 AR(4)` `EUR {s1_w['uc0_ar4']['c_opp']:.2f}`, `UC-0 ARMA(2,1)` `EUR {s1_w['uc0_arma21']['c_opp']:.2f}`, all `HIGH -> FCR_40MW`; while Beveridge-Nelson filtered `SD(E[c_t | I_t])` drops to `EUR {s1_w['bn_filtered_sd']['c_opp']:.2f} LOW -> FCR_60MW`, 15-min diff SD to `EUR {s1_w['diff15_resid_sd']['c_opp']:.2f} LOW -> FCR_60MW`, `HP(1600)` to `EUR {s1_w['hp_1600']['c_opp']:.2f} LOW`, and `Hamilton(24,4)` to `EUR {s1_w['hamilton_24_4']['c_opp']:.2f} HIGH`), `sigma_jump = {q4_bv['sig_jump_mw']:.4f} MW` under Bipower Variation (`{q4_bv['alone_fcr_block']}` alone), `{q4_med['sig_jump_mw']:.4f} MW` under MedRV (`{q4_med['alone_fcr_block']}`), `{q4_min['sig_jump_mw']:.4f} MW` under MinRV (`{q4_min['alone_fcr_block']}`), `{q4_tpv['sig_jump_mw']:.4f} MW` under Tripower (`{q4_tpv['alone_fcr_block']}`), `{q4_mad25['sig_jump_mw']:.4f} MW` under 25-tick MAD `4.0-sigma` (`{q4_mad25['alone_fcr_block']}`), `{q4_lbv35['sig_jump_mw']:.4f} MW` under local-BV `3.5-sigma` (`{q4_lbv35['alone_fcr_block']}`), `{q4_manc['sig_jump_mw']:.4f} MW` under calibrated Mancini LOO-Gaussian `2.85-sigma` (`{q4_manc['alone_fcr_block']}`), `{q4_gu['sig_jump_mw']:.4f} MW` under unconstrained Raw GARCH(1,1)-Merton (`{q4_gu['alone_fcr_block']}`, flagging `{s2_w['raw_garch_merton_uncon']['p_jump_pct']:.2f}% > 15%`), and `{q4_gmm2['sig_jump_mw']:.4f} MW` under global 2-GMM (`{q4_gmm2['alone_fcr_block']}`), and `R_vpp = {nk['r_vpp_mw']:.4f} MW` (`beta_DR = {nk['beta_dr']:.6f} kW/kWh`, `VPP_20MW`) under deterministic-kink NLLS or `{irw['r_vpp_mw']:.4f} MW` (`VPP_20MW`) under 25-bin heteroscedastic IRW-NLLS (and `{s3_w['poly2_p05']['r_vpp_mw']:.2f}` to `{s3_w['quantreg_95']['r_vpp_mw']:.2f} MW` under `Poly2`, slicing, QuantReg, SFA, and MoE). Critically, missing Steps 1 and 3 together (`UC-0` HIGH + deterministic-kink NLLS `VPP_20MW`) reinforces in the same downward direction to **`{wrs['s1_plus_s3_dropped']['call']}`** (zero double-error cancellation), while the full rigorous standard-DE route selects **`{wrs['rigorous_standard_de']['call']}`**. A direct data check under Schedule Sections 2.1, 2.2, and 2.3 rules out every single one: (a) orthogonal `UC-0` fails predictive BIC by `+{ba1['uc0_ar2']['dbic']:.2f}` (`AR(2)`), `+{ba1['uc0_ar2_meas']['dbic']:.2f}` (`AR(2)+Meas`), `+{ba1['uc0_ar4']['dbic']:.2f}` (`AR(4)`), and `+{ba1['uc0_arma21']['dbic']:.2f}` (`ARMA(2,1)`) and fails Ljung-Box(24) (`Q = {ba1['uc0_ar2']['lb24_q']:.1f}`, `p = 0.0000`), an `AR(1)` cycle fails by `Delta BIC = +{ba1['ar1_cycle_armax111']['dbic_vs_gold']:.2f}` (`LB24 = {ba1['ar1_cycle_armax111']['lb_q']:.1f}`), Beveridge-Nelson filtered SD violates the unconditional population `sigma_c` definition, and HP/Hamilton/Rolling filters carry no predictive log-likelihood; (b) Bipower, MedRV, MinRV, Tripower, MAD, local-BV, sparse Raw GARCH-Merton, and global 2-GMM all fail Schedule Section 2.2's held-out Q4 Gaussian diffusion calibration gate, Mancini LOO fails the untruncated 3-sigma tail rule (`P(|z| > 3.0) = {q4_manc['tail3_pct']:.3f}% < 0.15%`), and unconstrained Raw GARCH-Merton violates `p_jump <= 15%`; and (c) Maddala-Nelson dominates `Poly2`, SFA, ordinary MoE, and deterministic-kink NLLS by `Delta BIC = +{s3['dbic_vs_poly2']:.2f}`, `+{s3['dbic_vs_sfa']:.2f}`, `+{s3['dbic_vs_moe']:.2f}`, and `+{nk['dbic_vs_mn']:.2f}` (`Vuong z = +{nk['vuong_z_bic_adj']:.2f}`), while deterministic-kink NLLS (`t = {nk['cross3_t_stat']:.2f}`) and 25-bin IRW-NLLS (`t = {irw['cross_t_stat']:.2f}`) fail crossing-region residual unbiasedness (nested Clark-expectation NLLS cuts SSE by `{nk['clark_delta_sse']:.2f} kW^2`, `F = {nk['clark_f_stat']:.2f}`, restoring `R_vpp = {nk['clark_r_vpp_mw']:.2f} MW` `VPP_30MW`).
"""
    sub_path = out_root / "submission.md"
    sub_path.write_text(text.strip() + "\n", encoding="utf-8")
    return sub_path


# =============================================================================
# ORCHESTRATOR
# =============================================================================

def build_goldens(
    figs: Dict[str, Any] | None = None,
    out_root: str | Path = TASK_DIR,
    blocks_only: bool = False,
) -> Dict[str, Any]:
    out_root = Path(out_root).resolve()
    if figs is None:
        figs = json.loads((Path(GEN_DIR) / "figures.json").read_text(encoding="utf-8"))

    if blocks_only:
        sub_p = _write_submission_md(out_root, figs)
        return {"submission_md": str(sub_p)}

    golden_dir = out_root / "golden"
    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    golden_dir.mkdir(parents=True, exist_ok=True)

    csv_p = _write_reserve_dial_csv(golden_dir, figs)
    xlsx_p = _write_reserve_model_xlsx(golden_dir, figs)
    py_p = _write_upgraded_etl_py(golden_dir, figs)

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
    blocks_only = "--blocks-only" in sys.argv[1:]
    res = build_goldens(blocks_only=blocks_only)
    if blocks_only:
        print(f"Refreshed ag_task14 v10 submission.md only: {res['submission_md']}")
    else:
        print(f"Built ag_task14 v10 goldens and submission.md: golden.zip={Path(res['golden_zip']).stat().st_size:,} bytes")
