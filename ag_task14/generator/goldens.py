#!/usr/bin/env python3
"""
ag_task14 v8 -- Golden Deliverables, golden.zip, and submission.md Generator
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
        "abs_cov_wp_mw_eur_hr", "beta_imb_eur_mwh_per_mw", "jv_hr_mw2", "iv_hr_mw2",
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
            "abs_cov_wp_mw_eur_hr": f"{s1['abs_cov_wp']:.6f}",
            "beta_imb_eur_mwh_per_mw": f"{s1['beta_imb']:.6f}",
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
    vb = figs["variant_battery"]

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
        ("Merchant Opportunity Shadow Band", "LOW / MID / HIGH", "='02_CT_OU_Diffusion'!C10", "Schedule Sec. 2.1", "02_CT_OU_Diffusion", "@"),
        ("Minimum Annual Net Reserve Cost", "C(FCR_50MW)", "=MIN('05_Cost_Curve'!G6:G12)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Runner-Up Reserve Block", "2nd lowest C(R)", "=INDEX('05_Cost_Curve'!A6:A12,MATCH(SMALL('05_Cost_Curve'!G6:G12,2),'05_Cost_Curve'!G6:G12,0))", "Next-best discrete block", "05_Cost_Curve", "@"),
        ("Runner-Up Annual Net Reserve Cost", "C(Runner-Up)", "=SMALL('05_Cost_Curve'!G6:G12,2)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Annual Cost Savings vs Runner-Up", "C(Runner-Up) - C(Win)", "=C12-C10", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Continuous Cost-Minimizing Reserve", "R*_cont", "='05_Cost_Curve'!C16", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Required BESS Lock-Up at 50 MW", "R_bess(50) = max(0,50-R_vpp)", "=INDEX('05_Cost_Curve'!C6:C12,MATCH(C7,'05_Cost_Curve'!A6:A12,0))", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Step 1: Merchant Opportunity Shadow Rate", "c_opp = 1.65*(-Sigma_WP)", "='02_CT_OU_Diffusion'!C9", "EUR k/MW-yr", "02_CT_OU_Diffusion", "#,##0.000"),
        ("Step 2: Actuarial Contingency Jump Scale", "sigma_jump = sqrt(JV_ann/20500)", "='03_ACE_Deconvolution'!C10", "MW", "03_ACE_Deconvolution", "#,##0.000"),
        ("Step 3: Distributed VPP Firm Accreditation", "R_vpp = 105.0 * beta_DR", "='04_VPP_Short_Side'!C8", "MW", "04_VPP_Short_Side", "#,##0.000"),
        ("Valid-Estimator Battery Decision Flips", "6 x 6 x 6 valid grid", "='05_Cost_Curve'!C20", "flips / 216", "05_Cost_Curve", "#,##0"),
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
    _set_widths(ws0, {1: 40, 2: 28, 3: 18, 4: 24, 5: 22})

    # =========================================================================
    # Sheet 1: 01_Schedule_Inputs
    # =========================================================================
    ws1 = wb.create_sheet("01_Schedule_Inputs")
    ws1["A1"] = "Schedule IR-BAL-2028 Filed Contractual Constants & Band Boundaries"
    ws1["A1"].font = f_title
    _hdr_row(ws1, 4, ["Contract Parameter", "Symbol", "Filed Value", "Units", "Schedule Reference"])
    inp_rows = [
        ("Merchant opportunity shadow multiplier", "S1_OPP_MULT", c["S1_OPP_MULT"], "EUR k/MW-yr per (-Sigma_WP)", "Sec. 2.1", "0.00"),
        ("15-minute calendar telemetry intervals", "S1_N_TICKS", c["S1_N_TICKS"], "intervals", "Sec. 2.1", "#,##0"),
        ("Sampling step duration", "S1_DT_HR", c["S1_DT_HR"], "hours / interval", "Sec. 2.1", "0.00"),
        ("Total calendar operating hours", "S1_TOTAL_HRS", "=C6*C7", "hours", "Sec. 2.1", "#,##0.0"),
        ("REE 10-minute calendar intervals", "S2_N_TICKS", c["S2_N_TICKS"], "intervals", "Sec. 2.2", "#,##0"),
        ("Calendar year hours", "S2_TOTAL_HRS", c["S2_TOTAL_HRS"], "hours", "Sec. 2.2", "#,##0.0"),
        ("Actuarial jump-scale divisor", "S2_JUMP_DIVISOR", c["S2_JUMP_DIVISOR"], "MW^2 / MW^2", "Sec. 2.2", "#,##0.0"),
        ("Installed VPP fleet storage capacity", "S3_Q_VPP_MWH", c["S3_Q_VPP_MWH"], "MWh", "Sec. 2.3", "#,##0.0"),
        ("Convex BESS lock-up congestion slope", "KAPPA_CONG", c["KAPPA_CONG"], "EUR k/(MW^2 * yr)", "Sec. 3.1", "0.00"),
        ("Unserved contingency event penalty", "P_PEN", c["P_PEN_EURK_MW"], "EUR k/(MW * event)", "Sec. 3.1", "0.00"),
        ("Annual actuarial contingency windows", "N_YR", c["S2_N_ACTUARIAL_YR"], "windows/yr", "Sec. 3.1", "#,##0"),
        ("Annual penalty coefficient (P_pen * N_yr)", "PEN_ANNUAL_COEF", "=C14*C15", "EUR k/(MW * yr)", "Sec. 3.1", "#,##0.0"),
        ("Conformed DSO peak-shaving activations", "S3_N_EVENTS", c["S3_N_EVENTS"], "events (480 units / 48 subs)", "Sec. 2.3", "#,##0"),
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
    # Sheet 2: 02_CT_OU_Diffusion (Step 1)
    # =========================================================================
    ws2 = wb.create_sheet("02_CT_OU_Diffusion")
    ws2["A1"] = "Step 1: Coupled Continuous-Time Wind-SCADA & MIBEL Imbalance Diffusion (Matrix-Log + Lyapunov)"
    ws2["A1"].font = f_title
    _hdr_row(ws2, 4, ["Step 1 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s1_rows = [
        ("Signed Instantaneous Diffusion Covariance (Sigma_WP)", "Matrix-Log + Discrete Lyapunov (35,040 ticks)", s1["cov_wp_signed"], "MW * EUR/MWh / hr", "Input from ETL v3.0.0", "#,##0.0000"),
        ("Instantaneous Wind Diffusion Variance (Sigma_WW)", "Matrix-Log + Discrete Lyapunov (35,040 ticks)", s1["var_w_hr"], "MW^2 / hr", "Input from ETL v3.0.0", "#,##0.0000"),
        ("Magnitude |Sigma_WP|", "-Sigma_WP", "=-C5", "MW * EUR/MWh / hr", "Positive covariation magnitude", "#,##0.0000"),
        ("Instantaneous Imbalance Hedge Ratio (beta_imb)", "|Sigma_WP| / Sigma_WW", "=C7/C6", "EUR/MWh per MW", "Schedule Sec. 2.1", "0.0000"),
        ("Annualized Merchant Opportunity Shadow Rate (c_opp)", "1.65 * |Sigma_WP|", "='01_Schedule_Inputs'!C5*C7", "EUR k/MW-yr", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Merchant Opportunity Shadow Band", "Live band formula", "=IF(C9<'01_Schedule_Inputs'!C18,\"LOW\",IF(C9>='01_Schedule_Inputs'!C19,\"HIGH\",\"MID\"))", "LOW / MID / HIGH", "Certified band = MID", "@"),
        ("30-Min Subsampled CT-OU Sigma_WP", "Invariance check at dt = 0.50 hr", s1["valid_variants"]["v_sub30_lyap"]["cov_wp"], "MW * EUR/MWh / hr", "Time-step invariance verification", "#,##0.0000"),
        ("30-Min Subsampling Drift (Coupled CT-OU)", "|Sigma_30m - Sigma_15m| / |Sigma_15m|", "=ABS(C11-C5)/ABS(C5)", "ratio", "1.80% vs 45.23% discrete VAR(1) collapse", "0.00%"),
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

    ws2["A15"] = "Valid Coupled Continuous-Time OU Family (6 Estimators) vs Rejected Discrete / Decoupled Routes"
    ws2["A15"].font = f_h2
    _hdr_row(ws2, 16, ["Estimator / Approach", "Category", "Sigma_WP (signed)", "c_opp (EUR k/MW-yr)", "Band", "% vs Golden c_opp"])
    s1_comp = [
        ("Matrix-Log + Discrete Lyapunov (Golden)", "Valid", s1["valid_variants"]["golden"]["cov_wp"]),
        ("Matrix-Log + Empirical-V Lyapunov", "Valid", s1["valid_variants"]["v_emp_lyap"]["cov_wp"]),
        ("Exact Kronecker Integral Inversion", "Valid", s1["valid_variants"]["v_kron_inv"]["cov_wp"]),
        ("Direct Continuous-Time Gaussian SDE MLE", "Valid", s1["valid_variants"]["v_ct_mle"]["cov_wp"]),
        ("30-Min Subsampled Coupled CT-OU Embedding", "Valid", s1["valid_variants"]["v_sub30_lyap"]["cov_wp"]),
        ("Split-Half Pooled Coupled CT-OU Embedding", "Valid", s1["valid_variants"]["v_split_lyap"]["cov_wp"]),
        ("Legacy v2.4 15-Min First-Difference Covariance", "Rejected (Discrete)", s1["wrong_triages"]["legacy_diff15"]["cov_wp"]),
        ("Discrete VAR(1) Innovation Q15 / 0.25h", "Rejected (Coupled Bias)", s1["wrong_triages"]["var1_q15"]["cov_wp"]),
        ("Discrete VAR(4) Innovation Q4 / 0.25h", "Rejected (Coupled Bias)", s1["wrong_triages"]["var4_q15"]["cov_wp"]),
        ("Diagonal-Only Scalar Univariate OU", "Rejected (Off-Diag A_WP)", s1["wrong_triages"]["diag_scalar_ou"]["cov_wp"]),
        ("Discrete 30-Min VAR(1) Innovation Q30 / 0.50h", "Rejected (dt Collapse)", s1["wrong_triages"]["var1_30m"]["cov_wp"]),
        ("Discrete 60-Min VAR(1) Innovation Q60 / 1.00h", "Rejected (dt Collapse)", s1["wrong_triages"]["var1_60m"]["cov_wp"]),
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

    ws2["A31"] = "Coupled Generator Matrix A_hat, Discrete VAR(1) Whiteness & Time-Step Subsampling Diagnostics"
    ws2["A31"].font = f_h2
    _hdr_row(ws2, 32, ["Diagnostic Quantity", "Component 1 / Wind", "Component 2 / Price", "Interpretation"])
    diag_s1 = [
        ("Estimated Generator A_hat Row 1 (dW/dt)", s1["a_hat"][0][0], s1["a_hat"][0][1], "Wind reversion (-0.64/hr) + price-driven curtailment release (+1.05)"),
        ("Estimated Generator A_hat Row 2 (dP/dt)", s1["a_hat"][1][0], s1["a_hat"][1][1], "Slight surplus drag (-0.03) + fast aFRR/mFRR clearing (-2.86/hr)"),
        ("Transition Phi_15 Eigenvalues (Real Positive)", s1["phi_eigs"][0], s1["phi_eigs"][1], "Distinct positive real eigenvalues guarantee unique real logm(Phi)/dt"),
        ("Discrete VAR(1) Residual Lag-1 Autocorrelation", s1["var1_res_ac1_w"], s1["var1_res_ac1_p"], "Exact white noise -> fools Ljung-Box & VAR(4) checks"),
        ("30-Min Subsampling Collapse: VAR(1) vs CT-OU", "=ABS(C27-C24)/ABS(C24)", "=ABS(C21-C17)/ABS(C17)", "Discrete Q(dt)/dt collapses 45.2% vs 1.8% drift in coupled CT-OU"),
    ]
    for r_i, (nm, v1, v2, interp) in enumerate(diag_s1, 33):
        ws2.cell(r_i, 1, nm).font = f_lbl
        c2 = ws2.cell(r_i, 2, v1)
        c3 = ws2.cell(r_i, 3, v2)
        is_pct = (r_i == 37)
        c2.number_format = "0.00%" if is_pct else "0.000000"
        c3.number_format = "0.00%" if is_pct else "0.000000"
        c2.font = f_val if is_pct else f_inp
        c3.font = f_val if is_pct else f_inp
        if is_pct:
            c2.fill = warn_fill
            c3.fill = sel_fill
        ws2.cell(r_i, 4, interp).font = f_note
        for ci in range(1, 5):
            ws2.cell(r_i, ci).border = bdr
    _set_widths(ws2, {1: 46, 2: 24, 3: 18, 4: 26, 5: 18, 6: 18})

    # =========================================================================
    # Sheet 3: 03_ACE_Deconvolution (Step 2 -- Retained Proven L161)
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
        ("Actuarial Contingency Risk Scale (sigma_jump)", "sqrt(JV_ann / 20,500)", "=SQRT(C6/'01_Schedule_Inputs'!C11)", "MW", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Jump Variance Share of Total ACE Variation", "JV_ann / RV_ann", "=C6/C5", "share", "43.01% discrete contingency share", "0.00%"),
        ("Excess Kurtosis Surviving 25-Tick MAD 4.0-Sigma Cut", "Unflagged residual Gaussianity test", s2["unflagged_kurt_mad24"], "excess kurtosis", "Refutes 25-tick (+/-12) MAD 4.0-sigma cut (>35 SE)", "0.0000"),
        ("Bipower Zero-Density Ratio at |r|/sig_bp < 0.25", "Gaussian ceiling = 0.78965", s2["zero_dens_bp"], "density ratio", "+14.85% excess proves BV absorbs trips", "0.0000"),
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

    ws3["A15"] = "Valid SVJ / ECF Deconvolution Family (6 Estimators) vs Rejected Threshold / Bipower / Global Mixture Routes"
    ws3["A15"].font = f_h2
    _hdr_row(ws3, 16, ["Estimator / Approach", "Category", "JV_hr (MW^2/hr)", "JV_ann (MW^2/yr)", "sigma_jump (MW)", "% vs Golden"])
    s2_comp = [
        ("Smooth Gaussian-Kernel SVJ-EM Posterior (Golden)", "Valid", s2["valid_variants"]["golden"]["jv_hr"]),
        ("Smooth Gaussian-Kernel SVJ-EM (RV - IV)", "Valid", s2["valid_variants"]["v_svj_rviv"]["jv_hr"]),
        ("Bidirectional-EWMA SVJ-EM Posterior", "Valid", s2["valid_variants"]["v_svj_ewma"]["jv_hr"]),
        ("Volatility-Quartile Stratified MAD SVJ-EM", "Valid", s2["valid_variants"]["v_svj_strat_mad"]["jv_hr"]),
        ("Volatility-Quartile Stratified ECF Deconvolution", "Valid", s2["valid_variants"]["v_svj_strat_ecf"]["jv_hr"]),
        ("Volatility-Quartile Stratified RMS SVJ-EM", "Valid", s2["valid_variants"]["v_svj_strat_rms"]["jv_hr"]),
        ("Legacy v2.4 Static 3.0*SD Threshold", "Rejected (Static)", s2["wrong_triages"]["legacy_static_sd3"]["jv_hr"]),
        ("25-Tick (+/-12) Centered MAD 4.0-Sigma Truncation", "Rejected (Submerged)", s2["wrong_triages"]["mad24_4sigma"]["jv_hr"]),
        ("Bipower Variation (BNS 2004)", "Rejected (Non-Infill)", s2["wrong_triages"]["bipower_variation"]["jv_hr"]),
        ("Rolling 16h Std 3.0-Sigma Z-Score", "Rejected (Submerged)", s2["wrong_triages"]["rolling_std_3sigma"]["jv_hr"]),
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
    _set_widths(ws3, {1: 48, 2: 22, 3: 18, 4: 20, 5: 18, 6: 16})

    # =========================================================================
    # Sheet 4: 04_VPP_Short_Side (Step 3)
    # =========================================================================
    ws4 = wb.create_sheet("04_VPP_Short_Side")
    ws4["A1"] = "Step 3: Stochastic Feeder-Curtailed Short-Side VPP Firm Yield (Maddala-Nelson MLE)"
    ws4["A1"].font = f_title
    _hdr_row(ws4, 4, ["Step 3 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s3_rows = [
        ("Structural Marginal Peak-Shaving Slope (beta_DR)", "Exact Maddala-Nelson Normal Short-Side MLE", s3["beta_dr_kw_per_kwh"], "kW / kWh", "4,800 events across 480 units / 48 subs", "0.000000"),
        ("Implied Feeder Thermal Curtailment Share", "Mean P(Y_grid < Y_VPP | Y_obs)", s3["feeder_bind_rate"], "binding share", "Fraction of events capped by feeder headroom", "0.00%"),
        ("Unconstrained VPP Dispatch Share", "1 - feeder_bind_rate", "=1-C6", "unconstrained share", "Events operating on true battery branch", "0.00%"),
        ("Accredited Distributed VPP Firm Capacity (R_vpp)", "105.0 MWh * beta_DR", "='01_Schedule_Inputs'!C12*C5", "MW", "Feeds Sec. 3.1 R_bess(R)", "#,##0.0000"),
        ("VPP Firm Accreditation Tier", "Live 10 MW lower-bound formula", "=IF(C8<'01_Schedule_Inputs'!C20,\"VPP_10MW\",IF(C8<'01_Schedule_Inputs'!C21,\"VPP_20MW\",IF(C8<'01_Schedule_Inputs'!C22,\"VPP_30MW\",IF(C8<'01_Schedule_Inputs'!C23,\"VPP_40MW\",\"VPP_50MW\"))))", "10 MW tier", "Certified tier = VPP_30MW", "@"),
        ("BIC Dominance vs Quadratic Interaction (Poly2)", "BIC(Poly2) - BIC(MN)", s3["dbic_vs_poly2"], "Delta BIC", "Decisive likelihood advantage (>130)", "+#,##0.00"),
        ("BIC Dominance vs Stochastic Frontier (SFA)", "BIC(SFA) - BIC(MN)", s3["dbic_vs_sfa"], "Delta BIC", "Rules out one-sided inefficiency SFA", "+#,##0.00"),
        ("BIC Dominance vs Ordinary 2-Comp MoE", "BIC(MoE) - BIC(MN)", s3["dbic_vs_moe"], "Delta BIC", "Rules out unconstrained mixture gate", "+#,##0.00"),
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

    ws4["A15"] = "Valid Maddala-Nelson Short-Side Family (6 Estimators) vs Rejected Regression / Quantile / SFA / MoE Routes"
    ws4["A15"].font = f_h2
    _hdr_row(ws4, 16, ["Estimator / Approach", "Category", "beta_DR (kW/kWh)", "R_vpp (MW)", "VPP Tier", "% vs Golden"])
    s3_comp = [
        ("Exact Maddala-Nelson Normal Short-Side MLE (Golden)", "Valid", s3["valid_variants"]["golden"]["beta_dr"]),
        ("Exact Truncated-Normal Short-Side EM", "Valid", s3["valid_variants"]["v_mn_em"]["beta_dr"]),
        ("Student-t (df=15) Short-Side MLE", "Valid", s3["valid_variants"]["v_mn_t15"]["beta_dr"]),
        ("Logistic-Error Short-Side MLE", "Valid", s3["valid_variants"]["v_mn_logistic"]["beta_dr"]),
        ("Correlated Bivariate-Normal Short-Side MLE", "Valid", s3["valid_variants"]["v_mn_bvn"]["beta_dr"]),
        ("4-Corridor Stratified Maddala-Nelson MLE", "Valid", s3["valid_variants"]["v_mn_strat4"]["beta_dr"]),
        ("Legacy v2.4 Pooled Univariate OLS", "Rejected (Curtailment)", s3["wrong_triages"]["legacy_uni_ols"]["beta_dr"]),
        ("Multiple OLS (Controlling Load & Temp)", "Rejected (Curtailment)", s3["wrong_triages"]["multiple_ols"]["beta_dr"]),
        ("Top-15% Low-Load Headroom Slice OLS", "Rejected (Selection)", s3["wrong_triages"]["top15_headroom_ols"]["beta_dr"]),
        ("Quadratic Interaction Poly2 @ p05 Load", "Rejected (Atten.)", s3["wrong_triages"]["poly2_p05"]["beta_dr"]),
        ("Quadratic Interaction Poly2 @ Min Load", "Rejected (Atten.)", s3["wrong_triages"]["poly2_min"]["beta_dr"]),
        ("Quantile Regression (tau = 0.95)", "Rejected (Slope Cap)", s3["wrong_triages"]["quantreg_95"]["beta_dr"]),
        ("Standard Stochastic Frontier (SFA)", "Rejected (Wrong DGP)", s3["wrong_triages"]["std_sfa"]["beta_dr"]),
        ("Ordinary 2-Component Mixture of Experts", "Rejected (No min-Order)", s3["wrong_triages"]["ord_2comp_moe"]["beta_dr"]),
        ("Naive Average Yield Ratio mean(Y/X)", "Rejected (Intercept)", s3["wrong_triages"]["naive_avg_ratio"]["beta_dr"]),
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
    _set_widths(ws4, {1: 50, 2: 22, 3: 18, 4: 16, 5: 14, 6: 16})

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
        ws5.cell(idx, 4, f"=('02_CT_OU_Diffusion'!$C$9*C{idx})/1000").number_format = "#,##0.0000"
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

    ws5["A15"] = "Continuous Minimizer & Valid-Estimator Robustness Battery"
    ws5["A15"].font = f_h2
    rob_rows = [
        ("Continuous Cost-Minimizing Reserve (R*_cont, MW)", d["continuous_r_star_mw"], "#,##0.0000"),
        ("Continuous BESS Lock-Up (R*_cont - R_vpp, MW)", "=C16-'04_VPP_Short_Side'!C8", "#,##0.0000"),
        ("Valid-Estimator Battery Continuous R* Min (MW)", vb["r_cont_min_mw"], "#,##0.0000"),
        ("Valid-Estimator Battery Continuous R* Max (MW)", vb["r_cont_max_mw"], "#,##0.0000"),
        ("Decision Flips across 6 x 6 x 6 Valid Combinations", vb["flips"], "#,##0"),
        ("Valid-Estimator Runner-Up Margin Min (EUR M/yr)", vb["margin_min_eur_m"], "#,##0.0000"),
        ("Valid-Estimator Runner-Up Margin Max (EUR M/yr)", vb["margin_max_eur_m"], "#,##0.0000"),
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
    _set_widths(ws5, {1: 46, 2: 15, 3: 18, 4: 17, 5: 20, 6: 22, 7: 22, 8: 10, 9: 22, 10: 14})

    # =========================================================================
    # Sheet 6: 06_Conformation_Audit (Layer-1 Reconciliation & Exclusions)
    # =========================================================================
    ws6 = wb.create_sheet("06_Conformation_Audit")
    ws6["A1"] = "Telemetry Conformation Reconciliation & Scope Exclusion Ledger (ETL v3.0.0)"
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
        ("CHK-04", "Step 1 c_opp identity: 1.65 * (-Sigma_WP)", "='02_CT_OU_Diffusion'!C9", "=1.65*'02_CT_OU_Diffusion'!C7", "=IF(ABS(C8-D8)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-05", "Step 2 sigma_jump identity: sqrt(JV_ann / 20500)", "='03_ACE_Deconvolution'!C10", "=SQRT('03_ACE_Deconvolution'!C6/20500)", "=IF(ABS(C9-D9)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-06", "Step 3 R_vpp identity: 105.0 * beta_DR", "='04_VPP_Short_Side'!C8", "=105*'04_VPP_Short_Side'!C5", "=IF(ABS(C10-D10)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-07", "FCR_50MW cost matches MIN across all 7 blocks", "='05_Cost_Curve'!G9", "=MIN('05_Cost_Curve'!G6:G12)", "=IF(ABS(C11-D11)<0.000001,\"PASS\",\"FAIL\")"),
        ("CHK-08", "Runner-up margin exceeds EUR 0.40M/yr", "='00_Reserve_Dial'!C13", 0.40, "=IF(C12>D12,\"PASS\",\"FAIL\")"),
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
    cache_by_sheet[2]["C8"] = float(c["S1_N_TICKS"]) * float(c["S1_DT_HR"])
    cache_by_sheet[2]["C16"] = float(c["P_PEN_EURK_MW"]) * float(c["S2_N_ACTUARIAL_YR"])

    # Sheet 3 (02_CT_OU_Diffusion)
    c3 = cache_by_sheet[3]
    c3["C7"] = -s1["cov_wp_signed"]
    c3["C8"] = (-s1["cov_wp_signed"]) / s1["var_w_hr"]
    c3["C9"] = c["S1_OPP_MULT"] * (-s1["cov_wp_signed"])
    c3["C10"] = d["merchant_opp_band"]
    c3["C12"] = abs(s1["valid_variants"]["v_sub30_lyap"]["cov_wp"] - s1["cov_wp_signed"]) / abs(s1["cov_wp_signed"])
    for idx, (_, _, cov_v) in enumerate(s1_comp, 17):
        copp_v = max(0.0, -cov_v) * c["S1_OPP_MULT"]
        c3[f"D{idx}"] = copp_v
        c3[f"E{idx}"] = "LOW" if copp_v < c["OPP_BAND_LOW"] else ("HIGH" if copp_v >= c["OPP_BAND_HIGH"] else "MID")
        c3[f"F{idx}"] = (copp_v - c3["C9"]) / c3["C9"]
    # Row 37 diagnostic formulas
    c3["B37"] = abs(s1["wrong_triages"]["var1_30m"]["cov_wp"] - s1["wrong_triages"]["var1_q15"]["cov_wp"]) / abs(s1["wrong_triages"]["var1_q15"]["cov_wp"])
    c3["C37"] = abs(s1["valid_variants"]["v_sub30_lyap"]["cov_wp"] - s1["cov_wp_signed"]) / abs(s1["cov_wp_signed"])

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

    # Sheet 5 (04_VPP_Short_Side)
    c5 = cache_by_sheet[5]
    c5["C7"] = 1.0 - s3["feeder_bind_rate"]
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
        (9, c4["C10"], _m.sqrt(s2["jv_ann"] / 20500.0)),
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
    "abs_cov_wp": {s1['abs_cov_wp']:.6f},
    "beta_imb": {s1['beta_imb']:.6f},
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


class CoupledCtOuConformer:
    """Upgraded v3.0.0 Step 1 module: coupled continuous-time bivariate OU embedding (Matrix-Log + Lyapunov)."""

    OPP_MULT = 1.65
    DT_HR = 0.25

    def estimate(self, wind_rows: Sequence[Dict[str, Any]], price_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import linalg

        p_map = {{str(r["interval_utc"]): float(r["price_eur_mwh"]) for r in price_rows}}
        w_sorted = sorted(wind_rows, key=lambda r: int(r["epoch_sec"]))
        W = np.array([float(r["wind_mw"]) for r in w_sorted], dtype=float)
        P = np.array([p_map[str(r["interval_utc"])] for r in w_sorted], dtype=float)
        Y = np.column_stack([W, P])

        X0, X1 = Y[:-1], Y[1:]
        Xd = np.column_stack([np.ones(len(X0)), X0])
        B = np.linalg.lstsq(Xd, X1, rcond=None)[0]
        Phi = B[1:].T
        res = X1 - Xd @ B
        Q = (res.T @ res) / len(res)
        A_hat = linalg.logm(Phi).real / self.DT_HR
        V_hat = linalg.solve_discrete_lyapunov(Phi, Q)
        Sig_hat = -(A_hat @ V_hat + V_hat @ A_hat.T)
        Sig_hat = 0.5 * (Sig_hat + Sig_hat.T)

        cov_wp = float(Sig_hat[0, 1])
        var_w = float(Sig_hat[0, 0])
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
            "intervals": int(len(Y)),
        }}


class SmoothSvjAceDeconvolver:
    """Upgraded v3.0.0 Step 2 module: smooth Gaussian-kernel joint SVJ-EM contingency deconvolution."""

    JUMP_DIVISOR = 20500.0
    TICKS_PER_HR = 6.0

    def estimate(self, ace_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import ndimage

        ace_sorted = sorted(ace_rows, key=lambda r: int(r["epoch_sec"]))
        r = np.array([float(x["ace_delta_mw"]) for x in ace_sorted], dtype=float)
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
        zS = (Y - (aS + bX * X + bZ * Z)) / sS
        zD = (Y - (aD + g1 * W1 + g2 * W2)) / sD
        lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
        lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
        feeder_bind_rate = float(np.mean(1.0 / (1.0 + np.exp(np.clip(lt1 - lt2, -40.0, 40.0)))))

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

        wind_rows = _load_staged("conformed_wind_scada_15min.csv")
        price_rows = _load_staged("conformed_mibel_price_15min.csv")
        ace_rows = _load_staged("conformed_ree_ace_10min.csv")
        dso_rows = _load_staged("conformed_dso_dr_events.csv")
        oem_rows = _load_staged("conformed_vpp_oem_registry.csv")

        s1 = CoupledCtOuConformer().estimate(wind_rows, price_rows)
        s2 = SmoothSvjAceDeconvolver().estimate(ace_rows)
        s3 = MaddalaNelsonVppConformer().estimate(dso_rows, oem_rows)
        dec = ReserveDialOptimizer.solve(s1, s2, s3)

        certified = {{
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "decision": dec,
            "step1_coupled_ct_ou": s1,
            "step2_smooth_svj_em": s2,
            "step3_maddala_nelson": s3,
            "conformation_manifest_digest": manifest["manifest_digest_sha256"],
        }}
        (args.out / "certified_reserve_dial_v3.json").write_text(json.dumps(certified, indent=2) + "\\n", encoding="utf-8")

        if not args.quiet:
            print(format_console_report(manifest))
            print("=" * 76)
            print(f"CERTIFIED DECISION : {{dec['call']}}")
            print(f"  Step 1 (CT-OU)   : |Sigma_WP|={{s1['abs_cov_wp']:.4f}}, beta_imb={{s1['beta_imb']:.4f}}, c_opp={{s1['c_opp']:.4f}} EUR k/MW-yr ({{s1['merchant_opp_band']}})")
            print(f"  Step 2 (SVJ-EM)  : JV_hr={{s2['jv_hr']:.4f}}, IV_hr={{s2['iv_hr']:.4f}}, sigma_jump={{s2['sig_jump_mw']:.4f}} MW")
            print(f"  Step 3 (MN-MLE)  : beta_DR={{s3['beta_dr']:.6f}} kW/kWh, R_vpp={{s3['r_vpp_mw']:.4f}} MW ({{s3['vpp_tier_code']}}), bind={{s3['feeder_bind_rate']:.4f}}")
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
    ranked_curve = sorted(figs["cost_curve"], key=lambda r: r["cost_rank"])
    curve = {r["block_code"]: r for r in figs["cost_curve"]}
    win_row = curve[d["fcr_block_code"]]
    run_row = curve[d["runner_up_code"]]
    third_row = curve[d["third_place_code"]]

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
    nk = s3_w["det_kink_nlls"]

    # Build optional "How is each model stumped?" block whenever active platform run(s) are saved
    stump_block_md = ""
    pj_path = out_root / "pipeline.json"
    if pj_path.exists():
        pj = json.loads(pj_path.read_text(encoding="utf-8"))
        active_runs = (pj.get("runs") or {}).get("files") or []
        if active_runs and (out_root / active_runs[0]).exists():
            run1_raw = (out_root / active_runs[0]).read_text(encoding="utf-8")
            run1_norm = re.sub(r"\s+", " ", run1_raw.replace("\u2019", "'").replace("\u2018", "'")).strip()
            required_quotes = [
                "IV = BV = 44,909,533.29419646 MW^2/yr = 5,126.65905184891 MW^2/h (92.8560% of RV); JV = max(0, RV-IV) = 3,455,177.500964999 MW^2/yr = 394.4266553613013 MW^2/h (7.1440% of RV).",
                "I chose BV because the Schedule asks for continuous diffusion variance separated from discrete jump variation and BV is the standard realized-variation estimator under rare jumps; the static 3-SD clip is not a jump decomposition.",
                "threshold 3.5 local-BV sigma units gives about 9.434 MW and would tip selection to FCR_20MW, just under the 9.578382 MW break-even",
                "Naive plots show response saturating near 36-38 kW at high capacity while low-capacity response scales, and low-capacity response loading on SOC but not load/temperature, identifying a kink.",
                "I fit by damped nonlinear least squares (Gauss-Newton/Levenberg, SSE-accepting steps, three starts retaining lowest SSE) Y = min(a + beta_DR x kWh + c x SOC, C0 + CL x load_ratio + CT x temp_C) + eps.",
                "structural beta_DR = 0.23059827010382497 +/- 0.007231327620023534 kW/kWh of installed capacity before local feeder thermal/loading curtailment (NLLS residual rms 4.100773527447909 kW; capability-bound 1,907 events vs curtailment-bound 2,893 of 4,800).",
                "Checks of residuals by capacity, SOC, load, temperature, unit and substation showed no material structure beyond the min() model",
            ]
            for q in required_quotes:
                assert q in run1_norm, f"Stump quote not found verbatim in {active_runs[0]}: {q}"

            stump_block_md = f"""

## How is each model stumped?

Note: Single-response mode is active (`{active_runs[0]}`; no Response 2 was generated).

### Independent step 2: Smooth stochastic-volatility ACE jump deconvolution

**Where it fails:** Response 1 misses Independent step 2 completely (`0` of `3` certified figures inside band) and consequently commits to the wrong fast-reserve block (**`FCR_30MW`** at `C(30) = EUR 3.2909 million/yr`, `R* = 26.4506 MW`, versus golden **`{d['fcr_block_code']}`** at `C(50) = EUR {d['min_annual_cost_eur_m']:.4f} million/yr`, `R* = {d['continuous_r_star_mw']:.4f} MW`). After cleanly conforming all `52,560` 10-minute REE ACE increments (`RV = {s2['rv_ann']:,.2f} MW^2`, `{s2['rv_hr']:.4f} MW^2/hr`), Response 1 applies unthresholded Bipower Variation (`BV = (pi/2) sum |r_i||r_{{i-1}}|`), reporting `"IV = BV = 44,909,533.29419646 MW^2/yr = 5,126.65905184891 MW^2/h (92.8560% of RV); JV = max(0, RV-IV) = 3,455,177.500964999 MW^2/yr = 394.4266553613013 MW^2/h (7.1440% of RV)."` That yields `sigma_jump = 12.9825 MW` against the golden `{s2['sig_jump_mw']:.4f} MW` (band `{s2['bands']['sig_jump'][0]:.4f}` to `{s2['bands']['sig_jump'][1]:.4f} MW`), understating hourly jump variance `JV_hr` (`394.4267` vs golden `{s2['jv_hr']:.4f} MW^2/hr`, `{s2['jv_share_pct']:.2f}%` share) and overstating continuous wind-ramp diffusion `IV_hr` (`5,126.6591` vs golden `{s2['iv_hr']:.4f} MW^2/hr`). Response 1 defends the shortcut on textbook grounds (`"I chose BV because the Schedule asks for continuous diffusion variance separated from discrete jump variation and BV is the standard realized-variation estimator under rare jumps; the static 3-SD clip is not a jump decomposition."`) and checks only one nearby threshold variant (`"threshold 3.5 local-BV sigma units gives about 9.434 MW and would tip selection to FCR_20MW, just under the 9.578382 MW break-even"`), which moves even further away from the truth.

**Why it's fair:** Schedule IR-BAL-2028 Section 2.2 explicitly instructs the analyst to decompose realized 10-minute ACE squared variation across the full `52,560`-interval calendar-2027 stream (`8,760` hours) into continuous wind-ramp diffusion variance (`IV_ann`) and discrete contingency-trip jump variance (`JV_ann`), scaling via `sigma_jump = sqrt(JV_ann / 20,500)`. There is no planted row, clock bug, or hidden file; the synoptic storm volatility and submerged storm-coupled contingency trips run across the entire year in `ree_ace_10min_telemetry_2027.csv`. A careful analyst who tests the standardized residuals of Bipower Variation or local MAD truncation against Gaussianity sees the failure immediately in the conformed series itself: normalizing `|r_t|` by the locally smoothed Bipower volatility scale yields a zero-density ratio at `|r|/sig_bp < 0.25` of `{s2['zero_dens_bp']:.6f}` versus the `{s2['zero_dens_gaussian_ceiling']:.5f}` pure-Gaussian ceiling (`+{s2['zero_dens_excess_pct']:.2f}%` excess), proving that Bipower's local scale is severely inflated above true continuous diffusion volatility, while 25-tick MAD `4.0-sigma` truncation flags only `{s2['mad24_4s_flags']}` ticks (`{s2_w['mad24_4sigma']['sig_jump_mw']:.4f} MW`) and leaves unflagged standardized excess kurtosis of `{s2['unflagged_kurt_mad24']:.4f}`.

**Why it takes reasoning:** Rejecting the legacy `3.0-SD` SCADA alarm (`{s2_w['legacy_static_sd3']['jv_hr']:.4f} MW^2/hr`, `{s2_w['legacy_static_sd3']['sig_jump_mw']:.4f} MW`) is only the entry point. Every standard nonparametric replacement fails on submerged storm-coupled trips: Bipower Variation (`{s2_w['bipower_variation']['jv_hr']:.4f} MW^2/hr`, `{s2_w['bipower_variation']['sig_jump_mw']:.4f} MW`), 25-tick MAD `4.0-sigma` truncation (`{s2_w['mad24_4sigma']['jv_hr']:.4f} MW^2/hr`, `{s2_w['mad24_4sigma']['sig_jump_mw']:.4f} MW`), rolling `3.0-sigma` Z-scores (`{s2_w['rolling_std_3sigma']['jv_hr']:.4f} MW^2/hr`, `{s2_w['rolling_std_3sigma']['sig_jump_mw']:.4f} MW`), and Response 1's local-BV `3.5-sigma` threshold (`9.434 MW`) all absorb finite-activity trips into local scale estimates because adjacent-tick products and rolling medians rise during synoptic storms, while a global 2-component GMM (`{s2_w['global_gmm2']['jv_hr']:.4f} MW^2/hr`, `{s2_w['global_gmm2']['sig_jump_mw']:.4f} MW`) swings too far the other way by conflating smooth storm fronts with discrete trips. Separating the two requires jointly deconvolving smooth time-varying diffusion volatility and a bimodal submerged-jump distribution via smooth-kernel SVJ-EM (golden `{s2['sig_jump_mw']:.4f} MW`, RV-IV `{s2_v['v_svj_rviv']['sig_jump_mw']:.4f} MW`), bidirectional-EWMA SVJ-EM (`{s2_v['v_svj_ewma']['sig_jump_mw']:.4f} MW`), stratified MAD/RMS SVJ-EM (`{s2_v['v_svj_strat_mad']['sig_jump_mw']:.4f}` / `{s2_v['v_svj_strat_rms']['sig_jump_mw']:.4f} MW`), or volatility-quartile empirical characteristic function deconvolution (`{s2_v['v_svj_strat_ecf']['sig_jump_mw']:.4f} MW`).

### Independent step 3: Stochastic feeder-curtailed short-side VPP firm yield

**Where it fails:** Response 1 also misses Independent step 3 completely (`0` of `3` certified figures inside band) and commits to the wrong VPP accreditation tier (**`VPP_20MW`** at `{nk['r_vpp_mw']:.4f} MW` versus golden **`{d['vpp_tier_code']}`** at `{s3['r_vpp_mw']:.4f} MW`). After cleanly joining all `4,800` conformed DSO peak-shaving activations to the `480` active DER batteries across `48` substations, Response 1 correctly diagnoses a saturation kink (`"Naive plots show response saturating near 36-38 kW at high capacity while low-capacity response scales, and low-capacity response loading on SOC but not load/temperature, identifying a kink."`), but models it by deterministic-kink nonlinear least squares with a single homoskedastic error placed outside the `min()` operator: `"I fit by damped nonlinear least squares (Gauss-Newton/Levenberg, SSE-accepting steps, three starts retaining lowest SSE) Y = min(a + beta_DR x kWh + c x SOC, C0 + CL x load_ratio + CT x temp_C) + eps."` That specification returns `"structural beta_DR = 0.23059827010382497 +/- 0.007231327620023534 kW/kWh of installed capacity before local feeder thermal/loading curtailment (NLLS residual rms 4.100773527447909 kW; capability-bound 1,907 events vs curtailment-bound 2,893 of 4,800)."` Scaling across the `105.0 MWh` fleet yields `R_vpp = {nk['r_vpp_mw']:.4f} MW` (`VPP_20MW`, `[15, 25)` MW), far below golden `beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh` (band `{s3['bands']['beta_dr'][0]:.6f}` to `{s3['bands']['beta_dr'][1]:.6f}`), `R_vpp = {s3['r_vpp_mw']:.4f} MW` (`{d['vpp_tier_code']}`, band `{s3['bands']['r_vpp'][0]:.4f}` to `{s3['bands']['r_vpp'][1]:.4f} MW`), and structural feeder-binding probability `{s3['feeder_bind_pct']:.2f}%` (`{s3['feeder_bind_rate']:.6f}`, band `{s3['bands']['feeder_bind_rate'][0]:.4f}` to `{s3['bands']['feeder_bind_rate'][1]:.4f}`, versus Response 1's hard count `{nk['feeder_bind_count']:,}` of `4,800`, `{nk['feeder_bind_pct']:.2f}%`).

**Why it's fair:** Schedule IR-BAL-2028 Section 2.3 explicitly defines `beta_DR` across the `4,800` conformed activations as the true structural marginal peak-shaving capability per kWh of installed battery capacity prior to local 2027 distribution-feeder thermal and loading curtailment. Every observed dispatch in `dso_substation_dr_events_2027.csv` is strictly positive (minimum `{s3['y_obs_min_kw']:.4f} kW`) with no fixed censoring limit or planted anomaly; the two-sided stochastic minimum operates across every unit and substation. Response 1's own NLLS residual RMS (`{nk['rms_kw']:.4f} kW`) proves that event-level dispersion is large relative to the range of metered output, matching the two latent branch noise scales (`sigma_vpp = {s3['mn_params']['sigma_vpp']:.4f} kW` and `sigma_grid = {s3['mn_params']['sigma_grid']:.4f} kW`). When both latent capability and feeder thermal headroom carry random variation before the physical minimum acts, Jensen's inequality forces the true conditional expectation strictly below the deterministic kink `min(mu_S, mu_D)` near the crossover, leaving a sharp negative residual trough (`{nk['kink_mean_resid_kw']:.4f} kW`, `t = {nk['kink_t_stat']:.2f}` across `{nk['kink_n']}` tight-kink activations), compressed residual variance (`Levene F = {nk['levene_f']:.2f}`), and negative residual skewness (`{nk['kink_skew']:.4f}`) along the switching boundary (mirroring the `{s3['poly2_resid_skew']:.4f}` negative residual skewness in quadratic `Poly2`). Response 1 missed this empirical refutation because it only audited 1D marginal bins and unit means (`"Checks of residuals by capacity, SOC, load, temperature, unit and substation showed no material structure beyond the min() model"`) rather than checking residuals near the switching boundary or testing stochastic short-side likelihood (`logLik = {s3['loglik_mn']:.2f}`, `Delta BIC = +{nk['dbic_vs_mn']:.2f}` over deterministic-kink NLLS).

**Why it takes reasoning:** Moving past the legacy pooled OLS slope (`{s3_w['legacy_uni_ols']['beta_dr']:.6f} kW/kWh`, `{s3_w['legacy_uni_ols']['r_vpp_mw']:.4f} MW`, `VPP_10MW`) does not solve the step. Standard regression and frontier repairs all stay severely attenuated because stochastic regime overlap contaminates every reduced-form slice: multiple OLS (`{s3_w['multiple_ols']['beta_dr']:.6f}`, `{s3_w['multiple_ols']['r_vpp_mw']:.4f} MW`), top-15% low-load slicing (`{s3_w['top15_headroom_ols']['beta_dr']:.6f}`, `{s3_w['top15_headroom_ols']['r_vpp_mw']:.4f} MW`), quadratic `Poly2` at 5th-percentile (`{s3_w['poly2_p05']['beta_dr']:.6f}`, `{s3_w['poly2_p05']['r_vpp_mw']:.4f} MW`) or minimum load/temp (`{s3_w['poly2_min']['beta_dr']:.6f}`, `{s3_w['poly2_min']['r_vpp_mw']:.4f} MW`), 95th-percentile quantile regression (`{s3_w['quantreg_95']['beta_dr']:.4f}`, `{s3_w['quantreg_95']['r_vpp_mw']:.4f} MW`), standard stochastic frontier analysis (`{s3_w['std_sfa']['beta_dr']:.6f}`, `{s3_w['std_sfa']['r_vpp_mw']:.4f} MW`), ordinary 2-component mixture-of-experts (`{s3_w['ord_2comp_moe']['beta_dr']:.6f}`, `{s3_w['ord_2comp_moe']['r_vpp_mw']:.4f} MW`), and even Response 1's deterministic-kink NLLS (`{nk['beta_dr']:.6f}`, `{nk['r_vpp_mw']:.4f} MW`, `VPP_20MW`), whereas naive average ratios (`{s3_w['naive_avg_ratio']['beta_dr']:.6f}`, `{s3_w['naive_avg_ratio']['r_vpp_mw']:.4f} MW`) overshoot implausibly. Deterministic-kink NLLS fails specifically because placing noise outside `min()` treats regime assignment as noise-free, forcing the optimizer to pull the capability intercept up (`{s3['mn_params']['a_vpp']:.4f}` to `{nk['a_vpp']:.4f} kW`) and flatten `beta_DR` (`{s3['beta_dr_kw_per_kwh']:.6f}` to `{nk['beta_dr']:.6f} kW/kWh`) to approximate the smooth concave expectation `E[min(Y_VPP, Y_grid)]`; replacing the hard kink with Clark's smooth stochastic-minimum expectation inside NLLS alone cuts SSE by `{nk['clark_delta_sse']:.2f} kW^2` (`F = {nk['clark_f_stat']:.2f}`) and restores `beta_DR = {nk['clark_beta_dr']:.6f} kW/kWh` (`{nk['clark_r_vpp_mw']:.4f} MW`, `VPP_30MW`). Recovering the unbiased pre-curtailment capability slope requires formulating the Maddala-Nelson two-sided stochastic short-side disequilibrium likelihood (`f_S(y) * S_D(y) + f_D(y) * S_S(y)`), which decisively beats `Poly2` (`Delta BIC = +{s3['dbic_vs_poly2']:.2f}`), SFA (`+{s3['dbic_vs_sfa']:.2f}`), ordinary MoE (`+{s3['dbic_vs_moe']:.2f}`), and deterministic-kink NLLS (`+{nk['dbic_vs_mn']:.2f}`), and agrees tightly across exact truncated-normal EM (`{s3_v['v_mn_em']['beta_dr']:.6f}`, `{s3_v['v_mn_em']['r_vpp_mw']:.4f} MW`), Student-t15 (`{s3_v['v_mn_t15']['beta_dr']:.6f}`, `{s3_v['v_mn_t15']['r_vpp_mw']:.4f} MW`), Logistic (`{s3_v['v_mn_logistic']['beta_dr']:.6f}`, `{s3_v['v_mn_logistic']['r_vpp_mw']:.4f} MW`), correlated bivariate-normal (`{s3_v['v_mn_bvn']['beta_dr']:.6f}`, `{s3_v['v_mn_bvn']['r_vpp_mw']:.4f} MW`, `rho = {s3['bvn_rho_hat']:.4f}`), and 4-corridor stratified MLE (`{s3_v['v_mn_strat4']['beta_dr']:.6f}`, `{s3_v['v_mn_strat4']['r_vpp_mw']:.4f} MW`).

**Steps made:** Response 1 made telemetry conformation (`R1`: `35,040 / 35,040 / 52,560 / 4,800 / 480`, all 4 reference archives excluded, 3 requested deliverables built) and **Independent step 1: Continuous-time coupled wind-price diffusion and opportunity cost** (`Sigma_WP = -118.0081`, `beta_imb = 1.1845`, `c_opp = 194.7133 EUR k/MW-yr`, `MID` band via stationary bivariate `VAR(1)`, matrix-log generator `A = log(F)/0.25`, and empirical-V Lyapunov `Q = -(A Sigma + Sigma A')`), while missing both **Independent step 2** and **Independent step 3** and the combined recommendation (`FCR_30MW` and `VPP_20MW` vs golden `{d['fcr_block_code']}` and `{d['vpp_tier_code']}`)."""

    # Format full ranked block listing dynamically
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
                f"(+EUR {tot - d['min_annual_cost_eur_m']:.4f} million/yr; BESS lock-up rises to {rb:.4f} MW, "
                f"lifting congestion to EUR {row['cong_cost_eur_m']:.4f} million)."
            )
        elif rk == 3:
            rank_lines.append(
                f"- **{bc} (Rank 3):** EUR {tot:.4f} million/yr "
                f"(+EUR {tot - d['min_annual_cost_eur_m']:.4f} million/yr; shortfall penalty climbs to EUR {row['shortfall_pen_eur_m']:.4f} million)."
            )
        else:
            rank_lines.append(f"- **{bc} (Rank {rk}):** EUR {tot:.4f} million/yr.")
    rank_block_md = "\n".join(rank_lines)

    text = f"""## Final Recommendation

Lock in **{d['fcr_block_code']}** ({d['fcr_block_mw']} MW) for IberRed Grid Storage and Balancing S.A.'s 2028/29 Meseta Norte fast-reserve obligation, paired with **{d['vpp_tier_code']}** virtual power plant accreditation and the **{d['merchant_opp_band']}** merchant opportunity shadow band (**`{d['call']}`**).

Under Schedule IR-BAL-2028 Section 3.1, {d['fcr_block_code']} achieves the lowest expected annual net reserve cost across the seven contractual 10 MW blocks at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr** (continuous optimum {d['continuous_r_star_mw']:.3f} MW; grid-scale BESS lock-up {d['bess_lockup_discrete_mw']:.4f} MW after {s3['r_vpp_mw']:.4f} MW of accredited VPP cover). It saves **EUR {d['cost_margin_eur_m']:.4f} million/yr** (EUR {d['cost_margin_eur_k']:.1f} k/yr) against runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) and EUR {d['margin_vs_third_eur_m']:.4f} million/yr against third-place {d['third_place_code']} (EUR {d['third_place_cost_eur_m']:.4f} million/yr). Alternative coupled continuous-time diffusion embeddings, stochastic-volatility jump deconvolutions, and short-side disequilibrium estimators all support the same `{d['call']}` schedule.{stump_block_md}

## Supplementary Questions

**1. Optimal 2028/29 fast-reserve block, VPP accreditation tier, and annual cost curve.**
Locking `{d['call']}` requires {d['bess_lockup_discrete_mw']:.4f} MW of dedicated BESS capacity and incurs EUR {win_row['opp_cost_eur_m']:.4f} million in merchant opportunity cost, EUR {win_row['cong_cost_eur_m']:.4f} million in convex BESS lock-up congestion, and EUR {win_row['shortfall_pen_eur_m']:.4f} million in expected unserved contingency penalties (sum EUR {win_row['opp_cost_eur_m'] + win_row['cong_cost_eur_m'] + win_row['shortfall_pen_eur_m']:.4f} million/yr, matching exact EUR {d['min_annual_cost_eur_m']:.4f} million/yr). Full discrete block ranking across Schedule IR-BAL-2028:
{rank_block_md}

**2. What drives the merchant opportunity cost rate (`c_opp`)?**
Across the 35,040 conformed 15-minute intervals of calendar 2027 (8,760 hours), wind generation and MIBEL imbalance clearing prices co-evolve in continuous time with negative instantaneous wind-shock coupling (**Sigma_WP = {s1['cov_wp_signed']:.4f} MW * EUR/MWh per hr**, magnitude **{s1['abs_cov_wp']:.4f}**, instantaneous wind diffusion variance {s1['var_w_hr']:.4f} MW^2/hr, hedge ratio **beta_imb = {s1['beta_imb']:.4f} EUR/MWh per MW**). Applying Schedule Section 2.1's 1.65 multiplier yields **c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr**, placing IberRed squarely inside the **{d['merchant_opp_band']}** band (155.0 to 245.0 EUR k/MW-yr). Because high imbalance prices trigger positive intraday wind curtailment release (`A_WP = +{s1['a_hat'][0][1]:.4f}`) alongside fast 15-minute aFRR/mFRR clearing reversion (`A_PP = {s1['a_hat'][1][1]:.4f} hr^-1`), discrete-time 15-minute differences ({s1_w['legacy_diff15']['cov_wp']:.4f}, `c_opp = EUR {s1_w['legacy_diff15']['c_opp']:.4f} k/MW-yr`), exact discrete `VAR(1)` innovations ({s1_w['var1_q15']['cov_wp']:.4f}, `c_opp = EUR {s1_w['var1_q15']['c_opp']:.4f} k/MW-yr`), `VAR(4)` ({s1_w['var4_q15']['cov_wp']:.4f}), and decoupled diagonal scalar OU ({s1_w['diag_scalar_ou']['cov_wp']:.4f}, `c_opp = EUR {s1_w['diag_scalar_ou']['c_opp']:.4f} k/MW-yr`) severely understate instantaneous covariation and misclassify the shadow rate as LOW.

**3. What drives contingency jump risk (`sigma_jump`)?**
Total realized 10-minute REE Area Control Error variation over calendar 2027 (52,560 intervals, 8,760 hours) is {s2['rv_ann']:,.2f} MW^2/yr ({s2['rv_hr']:.4f} MW^2/hr). Smooth synoptic Atlantic weather fronts generate time-varying continuous ramp diffusion (**IV_hr = {s2['iv_hr']:.4f} MW^2/hr**, {s2['iv_ann']:,.2f} MW^2/yr), while discrete storm-coupled contingency trips carry posterior expected jump variance **JV_hr = {s2['jv_hr']:.4f} MW^2/hr** ({s2['jv_ann']:,.2f} MW^2/yr, **{s2['jv_share_pct']:.2f}%** of total ACE variance). Because `JV_hr` aggregates posterior expected squared jumps `E[J^2 | r]` and `IV_hr` aggregates kernel-smoothed diffusion variance `sigma_t^2`, their sum ({s2['iv_plus_jv_hr']:.4f} MW^2/hr) sits +{s2['iv_plus_jv_vs_rv_pct']:.2f}% above realized `RV_hr` ({s2['rv_hr']:.4f} MW^2/hr), whereas the exact additive difference `RV - IV` yields {s2['rv_minus_iv_jv_hr']:.4f} MW^2/hr and `sigma_jump = {s2_v['v_svj_rviv']['sig_jump_mw']:.4f} MW`. Scaling by Schedule Section 2.2's 20,500 divisor produces **sigma_jump = {s2['sig_jump_mw']:.4f} MW**. Because storm-coupled trips scale with elevated synoptic volatility around `2.3 * sigma_t`, local hard truncation (25-tick centered `+/-12`-tick MAD of `|r|` at 4.0-sigma yielding {s2_w['mad24_4sigma']['sig_jump_mw']:.4f} MW) and unthresholded Bipower Variation ({s2_w['bipower_variation']['sig_jump_mw']:.4f} MW) absorb submerged trips into continuous ramp variance, whereas static 3.0-SD alarming ({s2_w['legacy_static_sd3']['sig_jump_mw']:.4f} MW) and global 2-component GMM ({s2_w['global_gmm2']['sig_jump_mw']:.4f} MW) conflate storm fronts with discrete trips.

**4. What drives distributed VPP firm storage yield (`beta_DR` and `R_vpp`)?**
Across the 4,800 conformed DSO substation peak-shaving activations (480 active DER batteries across 48 Meseta Norte substations), every metered dispatch is strictly positive (minimum observed export {s3['y_obs_min_kw']:.4f} kW, with zero fixed inverter cap or boundary pile-up), yet reflects the unobserved short-side minimum of true battery peak-shaving capability (driven by `battery_kwh` and `pre_event_soc_frac`) and stochastic local distribution-feeder thermal headroom (driven by `feeder_load_ratio` and `transformer_temp_c`). Maximum-likelihood Maddala-Nelson short-side deconvolution shows that local feeder headroom bound **{s3['feeder_bind_pct']:.2f}%** of 2027 activations (`feeder_bind_rate = {s3['feeder_bind_rate']:.6f}`), leaving {s3['unconstrained_pct']:.2f}% operating on the unconstrained battery branch. Recovering the structural battery slope prior to 2027 local feeder curtailment yields **beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh**, accrediting **R_vpp = {s3['r_vpp_mw']:.4f} MW** over the 105.0 MWh VPP fleet — squarely inside **{d['vpp_tier_code']}** (25.0 to 35.0 MW). Reduced-form regressions, low-load slicing, quadratic extrapolation, upper-quantile regressions, stochastic frontier models, ordinary mixture gates, and deterministic-kink NLLS severely attenuate the slope ({s3_w['legacy_uni_ols']['r_vpp_mw']:.2f} to {nk['r_vpp_mw']:.2f} MW) and are decisively rejected by BIC (+{s3['dbic_vs_poly2']:.2f} vs quadratic Poly2, +{s3['dbic_vs_sfa']:.2f} vs SFA, +{s3['dbic_vs_moe']:.2f} vs ordinary 2-component MoE, +{nk['dbic_vs_mn']:.2f} vs deterministic-kink NLLS).

**5. Telemetry conformation accounting and deliverables.**
Running the sealed production conformation rules (`{man['watermark_seal_id']}`, 6 of 6 structural checks passing) conformed 15-minute wind SCADA ({w_c['raw_records']:,} raw to {w_c['conformed_records']:,}; {w_c['superseded_duplicates']:,} duplicates, {w_c['quarantined_status']:,} quarantined, {w_c['unit_conversions']:,} kW-to-MW conversions, {w_c['dst_fold_alignments']} October folds), 15-minute MIBEL imbalance prices ({p_c['raw_records']:,} to {p_c['conformed_records']:,}; {p_c['superseded_duplicates']:,} duplicates, {p_c['quarantined_status']:,} quarantined, {p_c['unit_conversions']:,} cEUR-to-EUR conversions, {p_c['dst_fold_alignments']} folds), 10-minute REE ACE ({a_c['raw_records']:,} to {a_c['conformed_records']:,} continuous UTC ticks; {a_c['superseded_duplicates']:,} duplicates, {a_c['quarantined_status']:,} quarantined, {a_c['unit_conversions']:,} kW conversions, {a_c['dst_fold_alignments']} October fold alignments), DSO peak-shaving activations ({d_c['raw_records']:,} to {d_c['conformed_records']:,}; {d_c['superseded_duplicates']} duplicates, {d_c['quarantined_status']} quarantined, {d_c['unit_conversions']} W-to-kW conversions), and the nested OEM battery registry ({o_c['raw_records']:,} to {o_c['conformed_records']:,}; {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups pruned, {o_c['superseded_duplicates']} duplicates, {o_c['quarantined_status']} retired/diagnostic quarantined, {o_c['unit_conversions']} Wh-to-kWh conversions). Four out-of-scope archives (Portugal REN imbalance, Ebro sister BESS benchmark, Pyrenees snowpack, Madrid municipal tariffs) were excluded per Schedule Section 1.1. Deliverables: `iberred_2028_reserve_dial.csv`, formula-driven 8-sheet `iberred_2028_reserve_model.xlsx` opening on `00_Reserve_Dial`, and upgraded production `iberred_telemetry_conformation_etl.py` v3.0.0 (`--input <archive_or_zip> --check` passing).

## Step-by-Step

### Independent step 1: Continuous-time coupled wind-price diffusion and opportunity cost

1. Conform `wind_scada_15min_telemetry_2027.jsonl` and `mibel_imbalance_15min_settlement_2027.csv` under watermark seal `{man['watermark_seal_id']}` (highest export batch revision, active statuses only, kW to MW and cEUR/MWh to EUR/MWh scaling, mixed ISO and Spanish local dates aligned to UTC including October autumn DST folds) to recover the gap-free 35,040-interval calendar-2027 UTC spine (8,760 hours, `dt = 0.25 hr`). Exclude `portugal_ren_imbalance_archive_2027.csv` per Schedule Section 1.1.
2. Estimate the discrete 15-minute `VAR(1)` transition `Y_(t+dt) = c + Phi * Y_t + e_t` on `Y_t = (W_t, P_t)'`. Although `VAR(1)` residuals pass standard lag-1 whiteness (`ac1_W = {s1['var1_res_ac1_w']:.6f}`, `ac1_P = {s1['var1_res_ac1_p']:.6f}`) and match `VAR(4)` (`{s1_w['var4_q15']['cov_wp']:.4f}` vs `{s1_w['var1_q15']['cov_wp']:.4f}`), subsampling the series at half-hour (30-minute) and hourly (60-minute) steps causes discrete `Q_WP(dt)/dt` to collapse from `{s1_w['var1_q15']['cov_wp']:.4f}` to `{s1_w['var1_30m']['cov_wp']:.4f}` (a {s1['sub30_drift_var1_pct']:.2f}% attenuation) and `{s1_w['var1_60m']['cov_wp']:.4f}`, proving finite-step coupled drift attenuation inside `Phi = exp(A * dt)`.
3. Verify that `Phi` has distinct positive real eigenvalues (`{s1['phi_eigs'][0]:.6f}`, `{s1['phi_eigs'][1]:.6f}`) and invert the continuous-time coupled generator `A_hat = logm(Phi) / 0.25` (eigenvalues `{s1['a_eigs'][0]:.6f}`, `{s1['a_eigs'][1]:.6f}`; price-responsive curtailment coupling `A_WP = +{s1['a_hat'][0][1]:.4f}`, fast clearing reversion `A_PP = {s1['a_hat'][1][1]:.4f}`).
4. Solve the discrete Lyapunov equation `V - Phi * V * Phi' = Q` for the stationary covariance `V_hat` and recover the continuous-time instantaneous diffusion covariance `Sigma_hat = -(A_hat * V_hat + V_hat * A_hat')`. Confirm time-step invariance via 30-minute subsampled CT-OU embedding (`{s1_v['v_sub30_lyap']['cov_wp']:.4f}`, relative drift only {s1['sub30_drift_lyap_pct']:.2f}%) and agreement across empirical-V Lyapunov (`{s1_v['v_emp_lyap']['cov_wp']:.4f}`), exact Kronecker integral inversion (`{s1_v['v_kron_inv']['cov_wp']:.4f}`), direct continuous-time Gaussian SDE MLE (`{s1_v['v_ct_mle']['cov_wp']:.4f}`), and split-half pooled embedding (`{s1_v['v_split_lyap']['cov_wp']:.4f}`).
5. Convert to Schedule Section 2.1's annualized merchant opportunity shadow rate `c_opp = 1.65 * (-Sigma_WP)` and classify against inclusive lower bounds 155.0 and 245.0 EUR k/MW-yr.

Result: `|Sigma_WP| = {s1['abs_cov_wp']:.4f} MW * EUR/MWh per hr` (signed `{s1['cov_wp_signed']:.4f}`), `beta_imb = {s1['beta_imb']:.4f} EUR/MWh per MW`, `c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr` (**{d['merchant_opp_band']}** band).

### Independent step 2: Smooth stochastic-volatility ACE jump deconvolution

1. Conform `ree_ace_10min_telemetry_2027.csv` under watermark seal `{man['watermark_seal_id']}` (quarantining {a_c['quarantined_status']:,} diagnostic/loopback/retracted rows, superseding {a_c['superseded_duplicates']:,} batch revisions, scaling {a_c['unit_conversions']:,} kW records to MW, and aligning all {a_c['dst_fold_alignments']} October 31 Madrid DST fold intervals) to construct the gap-free 52,560-interval calendar-2027 UTC spine (8,760 hours; total realized squared ACE variation {s2['rv_ann']:,.2f} MW^2/yr, {s2['rv_hr']:.4f} MW^2/hr).
2. Run distributional checks against hard truncation and multipower shortcuts: a 25-tick (`+/-12`-tick) centered MAD of `|r|` (nearest-edge padded, scaled by `1/0.67448975`) at `4.0-sigma` flags only {s2['mad24_4s_flags']} ticks and leaves standardized unflagged excess kurtosis of `{s2['unflagged_kurt_mad24']:.4f}` (`>35 SE` above Gaussian), while Bipower Variation's locally smoothed scale yields a zero-density ratio at `|r|/sig_bp < 0.25` of `{s2['zero_dens_bp']:.4f}` versus the `{s2['zero_dens_gaussian_ceiling']:.5f}` Gaussian ceiling (`+{s2['zero_dens_excess_pct']:.2f}%` excess), proving that storm-coupled discrete contingency trips remain submerged around `2.3 * sigma_t` and are absorbed into Bipower and MAD scale estimates.
3. Fit the nonparametric smooth Gaussian-kernel joint stochastic-volatility-with-jumps (SVJ) EM deconvolution: initialize local scale `sigma_t` via a 109-tick centered median filter of `|r|` (nearest-edge padding, divided by `0.67448975`, floored at `1.0 MW`), uniform jump probability `p_t = 0.07`, symmetric bimodal standardized jump mean `m_j = 2.25`, and jump variance ratio `v_j = 0.06` (`r_t | jump ~ N(+/-m_j * sigma_t, (1 + v_j) * sigma_t^2)`). Run 32 deterministic EM iterations estimating `m_j` (clamped to `[1.2, 4.5]`), `v_j` (estimated jointly in each M-step with floor `0.005`), and 8 volatility-octile jump probabilities `p_t`, updating `sigma_t^2` by Gaussian-kernel smoothing (half-width 120 ticks, bandwidth 32 ticks or 5.3 h, edge-normalized via same-length kernel convolution of ones) of the posterior expected squared diffusion component `E[r_diff,t^2 | r_t]`. Aggregate `IV_ann = sum(sigma_t^2)` alongside posterior expected discrete jump variance `JV_ann = sum(E[J_t^2 | r_t])` (with `IV_hr + JV_hr = {s2['iv_plus_jv_hr']:.4f} MW^2/hr`, +{s2['iv_plus_jv_vs_rv_pct']:.2f}% vs `RV_hr`).
4. Confirm tight stability across five independent non-threshold deconvolution estimators: Gaussian-kernel RV-minus-IV (`{s2_v['v_svj_rviv']['sig_jump_mw']:.4f} MW`, {s2['posterior_vs_rviv_sig_diff_pct']:.2f}% in `sigma_jump` and {s2['posterior_vs_rviv_diff_pct']:.2f}% in `JV` from posterior; `JV_hr = {s2['rv_minus_iv_jv_hr']:.4f} MW^2/hr`), bidirectional-EWMA SVJ-EM (`{s2_v['v_svj_ewma']['sig_jump_mw']:.4f} MW`), volatility-quartile stratified MAD SVJ-EM (`{s2_v['v_svj_strat_mad']['sig_jump_mw']:.4f} MW`), volatility-quartile empirical characteristic function deconvolution (`{s2_v['v_svj_strat_ecf']['sig_jump_mw']:.4f} MW`), and stratified RMS SVJ-EM (`{s2_v['v_svj_strat_rms']['sig_jump_mw']:.4f} MW`).
5. Apply Schedule Section 2.2 scaling `sigma_jump = sqrt(JV_ann / 20,500)` and compute hourly variance rates `JV_hr = JV_ann / 8,760` and `IV_hr = IV_ann / 8,760`.

Result: `JV_hr = {s2['jv_hr']:.4f} MW^2/hr` ({s2['jv_ann']:,.2f} MW^2/yr, {s2['jv_share_pct']:.2f}% share), `IV_hr = {s2['iv_hr']:.4f} MW^2/hr` ({s2['iv_ann']:,.2f} MW^2/yr), and `sigma_jump = {s2['sig_jump_mw']:.4f} MW`.

### Independent step 3: Stochastic feeder-curtailed short-side VPP firm yield

1. Conform `dso_substation_dr_events_2027.csv` and nested `vpp_oem_battery_registry_2027.json` under watermark seal `{man['watermark_seal_id']}` (pruning {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups, quarantining {d_c['quarantined_status']} DSO and {o_c['quarantined_status']} OEM tombstones, superseding {d_c['superseded_duplicates']} DSO and {o_c['superseded_duplicates']} OEM revisions, and scaling W to kW and Wh to kWh) to recover 4,800 conformed activations joined cleanly on `unit_id` to 480 active DER units across 48 substations.
2. Inspect the conditional response surface of metered `peak_shave_kw` (`min = {s3['y_obs_min_kw']:.4f} kW`, strictly positive with zero fixed cap): quadratic interaction regression exhibits negative residual skewness (`{s3['poly2_resid_skew']:.4f}`) and flattens sharply with higher `feeder_load_ratio` and `transformer_temp_c`, signalling a two-sided stochastic minimum `Y = min(Y_VPP, Y_grid)` rather than an additive mean shift or fixed truncation limit.
3. Specify the exact Maddala-Nelson (1974) short-side disequilibrium likelihood with disjoint physical shifters — VPP capability `Y_VPP = a_S + beta_DR * battery_kwh + gamma_soc * pre_event_soc_frac + e_S` and stochastic dynamic feeder thermal ceiling `Y_grid = a_D + gamma_load * feeder_load_ratio + gamma_temp * transformer_temp_c + e_D` — and maximize the exact joint log-likelihood `sum log[f_S(y) * S_D(y) + f_D(y) * S_S(y)]` via BFGS (`logLik = {s3['loglik_mn']:.4f}`, `sigma_vpp = {s3['mn_params']['sigma_vpp']:.4f} kW`, `sigma_grid = {s3['mn_params']['sigma_grid']:.4f} kW`).
4. Verify decisive likelihood dominance (`Delta BIC = +{s3['dbic_vs_poly2']:.2f}` vs quadratic Poly2, `+{s3['dbic_vs_sfa']:.2f}` vs standard SFA, `+{s3['dbic_vs_moe']:.2f}` vs ordinary 2-component MoE, `+{nk['dbic_vs_mn']:.2f}` vs deterministic-kink NLLS) and tight cross-family agreement across exact truncated-normal EM (`{s3_v['v_mn_em']['beta_dr']:.6f} kW/kWh`, `{s3_v['v_mn_em']['r_vpp_mw']:.4f} MW`), Student-t15 short-side MLE (`{s3_v['v_mn_t15']['beta_dr']:.6f}`, `{s3_v['v_mn_t15']['r_vpp_mw']:.4f} MW`), Logistic short-side MLE (`{s3_v['v_mn_logistic']['beta_dr']:.6f}`, `{s3_v['v_mn_logistic']['r_vpp_mw']:.4f} MW`), Correlated Bivariate-Normal short-side MLE (`{s3_v['v_mn_bvn']['beta_dr']:.6f}`, `rho = {s3['bvn_rho_hat']:.4f}`, `{s3_v['v_mn_bvn']['r_vpp_mw']:.4f} MW`), and 4-Corridor Stratified MN MLE (`{s3_v['v_mn_strat4']['beta_dr']:.6f}`, `{s3_v['v_mn_strat4']['r_vpp_mw']:.4f} MW`).
5. Compute posterior feeder-binding probability (`feeder_bind_rate = {s3['feeder_bind_rate']:.6f}`), scale by Schedule Section 2.3's 105.0 MWh VPP fleet (`R_vpp = 105.0 * beta_DR`), and classify against inclusive lower-bound 10 MW accreditation tranches.

Result: `beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh`, `R_vpp = {s3['r_vpp_mw']:.4f} MW` (**{d['vpp_tier_code']}** tier), and `feeder_bind_rate = {s3['feeder_bind_rate']:.6f}` ({s3['feeder_bind_pct']:.2f}%).

### Combine

Substitute `c_opp = {s1['c_opp_eur_k_mw_yr']:.4f}` EUR k/MW-yr, `sigma_jump = {s2['sig_jump_mw']:.4f}` MW, and `R_vpp = {s3['r_vpp_mw']:.4f}` MW into Schedule IR-BAL-2028 Section 3.1's convex annual reserve cost objective `C(R) = [c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 1,600 * sigma_jump * exp(-R / sigma_jump)] / 1,000` with `R_bess(R) = max(0, R - R_vpp)`. Bounded continuous minimization returns `R* = {d['continuous_r_star_mw']:.3f} MW` (`R_bess = {d['bess_lockup_continuous_mw']:.3f} MW`). Evaluating the seven contractual 10 MW blocks (20 to 80 MW) selects **{d['fcr_block_code']}** at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr**, beating runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) by **EUR {d['cost_margin_eur_m']:.4f} million/yr**. Substituting any valid alternative estimator across the three stages keeps `R*` within [{vb['r_cont_min_mw']:.3f}, {vb['r_cont_max_mw']:.3f}] MW and preserves the identical **`{d['call']}`** commitment.

## Alternative Answers / Paths

### Valid routes

- **Exact Kronecker Integral Inversion (Step 1):** yields `|Sigma_WP| = {s1_v['v_kron_inv']['abs_cov_wp']:.4f}`, `c_opp = EUR {s1_v['v_kron_inv']['c_opp']:.4f} k/MW-yr` (MID band), keeping `{d['call']}` unchanged.
- **30-Min Subsampled Coupled CT-OU Embedding (Step 1):** yields `|Sigma_WP| = {s1_v['v_sub30_lyap']['abs_cov_wp']:.4f}`, `c_opp = EUR {s1_v['v_sub30_lyap']['c_opp']:.4f} k/MW-yr` (MID band), keeping `{d['call']}` unchanged.
- **Bidirectional-EWMA Smooth SVJ-EM Deconvolution (Step 2):** yields `JV_hr = {s2_v['v_svj_ewma']['jv_hr']:.4f} MW^2/hr`, `sigma_jump = {s2_v['v_svj_ewma']['sig_jump_mw']:.4f} MW`, keeping `{d['call']}` unchanged.
- **Volatility-Quartile Stratified ECF Deconvolution (Step 2):** yields `JV_hr = {s2_v['v_svj_strat_ecf']['jv_hr']:.4f} MW^2/hr`, `sigma_jump = {s2_v['v_svj_strat_ecf']['sig_jump_mw']:.4f} MW`, keeping `{d['call']}` unchanged.
- **Exact Truncated-Normal Short-Side EM (Step 3):** yields `beta_DR = {s3_v['v_mn_em']['beta_dr']:.6f} kW/kWh`, `R_vpp = {s3_v['v_mn_em']['r_vpp_mw']:.4f} MW` (VPP_30MW), keeping `{d['call']}` unchanged.
- **Correlated Bivariate-Normal Short-Side MLE (Step 3):** yields `beta_DR = {s3_v['v_mn_bvn']['beta_dr']:.6f} kW/kWh`, `R_vpp = {s3_v['v_mn_bvn']['r_vpp_mw']:.4f} MW` (VPP_30MW), keeping `{d['call']}` unchanged.

### Tempting wrong approaches

1. **Adopting the shipped v2.4 legacy staging outputs directly (15-min first-difference covariation + static 3.0*SD ACE tagger + pooled univariate OLS):** produces `c_opp = EUR {s1_w['legacy_diff15']['c_opp']:.4f} k/MW-yr` (LOW), `sigma_jump = {s2_w['legacy_static_sd3']['sig_jump_mw']:.4f} MW`, and `R_vpp = {s3_w['legacy_uni_ols']['r_vpp_mw']:.4f} MW` (`beta_DR = {s3_w['legacy_uni_ols']['beta_dr']:.6f} kW/kWh`, VPP_10MW), selecting the wrong commitment **`{wrs['legacy_etl_v24']['call']}`** (continuous optimum {wrs['legacy_etl_v24']['r_cont_mw']:.2f} MW). A direct data check rules it out on all three feeds: 15-minute first differences absorb coupled drift reversion, a static 3.0-SD alarm conflates storm wind volatility with discrete trips, and pooled OLS conflates battery capability with {s3['feeder_bind_pct']:.2f}% feeder thermal curtailment.
2. **Self-confirming textbook econometric, multipower, and deterministic-kink replacements (exact discrete `VAR(1)`/`VAR(4)` or diagonal scalar OU + 25-tick `+/-12` centered MAD of `|r|` at 4.0-sigma or Bipower Variation + quadratic `Poly2` at 5th-percentile load/temp, headroom slicing, upper-quantile regression, SFA, ordinary MoE, or deterministic-kink additive-error NLLS `Y = min(a + beta_DR*kWh + c*SOC, C0 + c_L*load + c_T*temp) + eps`):** produces `c_opp = EUR {s1_w['var1_q15']['c_opp']:.4f} k/MW-yr` (LOW; `VAR(4)` agrees identically at EUR {s1_w['var4_q15']['c_opp']:.4f} k/MW-yr; diagonal scalar OU still lands LOW at EUR {s1_w['diag_scalar_ou']['c_opp']:.4f} k/MW-yr), `sigma_jump = {s2_w['mad24_4sigma']['sig_jump_mw']:.4f} MW` under 25-tick (`+/-12`) centered MAD of `|r|` at `4.0-sigma` (`JV_hr = {s2_w['mad24_4sigma']['jv_hr']:.4f} MW^2/hr`, {s2['mad24_4s_flags']} ticks) corroborated by unthresholded Bipower Variation (`JV_hr = {s2_w['bipower_variation']['jv_hr']:.4f} MW^2/hr`, `sigma_jump = {s2_w['bipower_variation']['sig_jump_mw']:.4f} MW` — both locking the wrong block **`{s2_w['bipower_variation']['alone_fcr_block']}`** even with exact Steps 1 and 3, while global 2-component GMM overshoots to {s2_w['global_gmm2']['sig_jump_mw']:.4f} MW and `FCR_60MW`), and `R_vpp = {s3_w['poly2_p05']['r_vpp_mw']:.4f} MW` under quadratic interaction `Poly2` evaluated at the 5th-percentile feeder load and transformer temperature (`beta_DR = {s3_w['poly2_p05']['beta_dr']:.6f} kW/kWh`, VPP_10MW; top-15% low-load slicing {s3_w['top15_headroom_ols']['r_vpp_mw']:.2f} MW, `Poly2` at min load/temp {s3_w['poly2_min']['r_vpp_mw']:.2f} MW, 95th-percentile quantile regression {s3_w['quantreg_95']['r_vpp_mw']:.2f} MW, standard SFA {s3_w['std_sfa']['r_vpp_mw']:.2f} MW, ordinary 2-component MoE {s3_w['ord_2comp_moe']['r_vpp_mw']:.2f} MW, naive average ratio `mean(Y/X)` {s3_w['naive_avg_ratio']['r_vpp_mw']:.2f} MW) or `beta_DR = {nk['beta_dr']:.6f} kW/kWh` and `R_vpp = {nk['r_vpp_mw']:.4f} MW` (`VPP_20MW`, curtailment share `{nk['feeder_bind_pct']:.2f}%`, `{nk['feeder_bind_count']:,}` of `4,800` activations) under deterministic-kink additive-error NLLS (flipping the VPP tier alone to **`{nk['alone_call']}`** and paired with Bipower Variation to **`{nk['with_bv_call']}`**), while the full rigorous standard-DE route selects **`{wrs['rigorous_standard_de']['call']}`** (continuous optimum {wrs['rigorous_standard_de']['r_cont_mw']:.2f} MW). A direct data check rules it out on every stage: (a) 30-minute subsampling collapses discrete `Q(dt)/dt` by {s1['sub30_drift_var1_pct']:.2f}% while omitting off-diagonal `A_WP = +{s1['a_hat'][0][1]:.4f}` biases diagonal OU; (b) unflagged 25-tick MAD `4.0-sigma` residuals retain non-Gaussian excess kurtosis of `{s2['unflagged_kurt_mad24']:.4f}` (`>35 SE`) and Bipower's zero-density ratio at `|r|/sig_bp < 0.25` reaches `{s2['zero_dens_bp']:.4f}` vs the `{s2['zero_dens_gaussian_ceiling']:.5f}` pure-Gaussian ceiling (`+{s2['zero_dens_excess_pct']:.2f}%` excess proving submerged `2.3 * sigma_t` trips inflate Bipower scale); and (c) Maddala-Nelson dominates `Poly2`, SFA, ordinary MoE, and deterministic-kink NLLS by `Delta BIC = +{s3['dbic_vs_poly2']:.2f}`, `+{s3['dbic_vs_sfa']:.2f}`, `+{s3['dbic_vs_moe']:.2f}`, and `+{nk['dbic_vs_mn']:.2f}` (`Vuong z = +{nk['vuong_z_bic_adj']:.2f}`), `Poly2` leaves negative residual skewness (`{s3['poly2_resid_skew']:.4f}`), comparable two-sided noise scales cap upper-quantile regression well below structural `beta_DR`, and deterministic-kink NLLS suffers Jensen's inequality attenuation directly exposed on its own residuals by a `{nk['kink_mean_resid_kw']:.4f} kW` tight-kink bias (`t = {nk['kink_t_stat']:.2f}`, `n = {nk['kink_n']}`), kink negative skewness (`{nk['kink_skew']:.4f}`), Clark variance compression near the crossing (`Levene F = {nk['levene_f']:.2f}`), and a strictly nested Clark-expectation NLLS test (`F = {nk['clark_f_stat']:.2f}`, cutting SSE by `{nk['clark_delta_sse']:.2f} kW^2` and restoring `beta_DR = {nk['clark_beta_dr']:.6f} kW/kWh`, `R_vpp = {nk['clark_r_vpp_mw']:.4f} MW` `VPP_30MW`).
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
    blocks_only = "--blocks-only" in sys.argv[1:]
    res = build_goldens(blocks_only=blocks_only)
    if blocks_only:
        print(f"Refreshed ag_task14 v8 submission.md only: {res['submission_md']}")
    else:
        print(f"Built ag_task14 v8 goldens & submission.md: golden.zip={Path(res['golden_zip']).stat().st_size:,} bytes")
