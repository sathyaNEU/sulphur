#!/usr/bin/env python3
"""
ag_task14 v9 -- Golden Deliverables, golden.zip, and submission.md Generator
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
        "delta_forward_weight", "beta_perm_eur_mwh_per_mw", "jv_hr_mw2", "iv_hr_mw2",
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
            "delta_forward_weight": f"{s1['delta_forward']:.6f}",
            "beta_perm_eur_mwh_per_mw": f"{s1['beta_perm']:.6f}",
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
    q4a = s2["q4_acceptance_audit"]
    q4_s1 = s1["q4_euler_checks"]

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
        ("Merchant Opportunity Shadow Band", "LOW / MID / HIGH", "='02_RE_Euler_OppCost'!C9", "Schedule Sec. 2.1", "02_RE_Euler_OppCost", "@"),
        ("Minimum Annual Net Reserve Cost", "C(FCR_50MW)", "=MIN('05_Cost_Curve'!G6:G12)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Runner-Up Reserve Block", "2nd lowest C(R)", "=INDEX('05_Cost_Curve'!A6:A12,MATCH(SMALL('05_Cost_Curve'!G6:G12,2),'05_Cost_Curve'!G6:G12,0))", "Next-best discrete block", "05_Cost_Curve", "@"),
        ("Runner-Up Annual Net Reserve Cost", "C(Runner-Up)", "=SMALL('05_Cost_Curve'!G6:G12,2)", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Annual Cost Savings vs Runner-Up", "C(Runner-Up) - C(Win)", "=C12-C10", "EUR M/yr", "05_Cost_Curve", "#,##0.0000"),
        ("Continuous Cost-Minimizing Reserve", "R*_cont", "='05_Cost_Curve'!C16", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Required BESS Lock-Up at 50 MW", "R_bess(50) = max(0,50-R_vpp)", "=INDEX('05_Cost_Curve'!C6:C12,MATCH(C7,'05_Cost_Curve'!A6:A12,0))", "MW", "05_Cost_Curve", "#,##0.000"),
        ("Step 1: Merchant Opportunity Shadow Rate", "c_opp = 52.0 * beta_perm", "='02_RE_Euler_OppCost'!C8", "EUR k/MW-yr", "02_RE_Euler_OppCost", "#,##0.000"),
        ("Step 2: Actuarial Contingency Jump Scale", "sigma_jump = sqrt(JV_ann/18500)", "='03_ACE_Deconvolution'!C10", "MW", "03_ACE_Deconvolution", "#,##0.000"),
        ("Step 3: Distributed VPP Firm Accreditation", "R_vpp = 105.0 * beta_DR", "='04_VPP_Short_Side'!C8", "MW", "04_VPP_Short_Side", "#,##0.000"),
        ("FCR_50MW sigma_jump Safety Headroom", "min(to FCR_40, to FCR_60)", "=MIN('05_Cost_Curve'!C21,'05_Cost_Curve'!C22)", "MW to nearest block switch", "05_Cost_Curve", "#,##0.00"),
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
    _set_widths(ws0, {1: 42, 2: 30, 3: 18, 4: 24, 5: 22})

    # =========================================================================
    # Sheet 1: 01_Schedule_Inputs
    # =========================================================================
    ws1 = wb.create_sheet("01_Schedule_Inputs")
    ws1["A1"] = "Schedule IR-BAL-2028 Filed Contractual Constants and Band Boundaries"
    ws1["A1"].font = f_title
    _hdr_row(ws1, 4, ["Contract Parameter", "Symbol", "Filed Value", "Units", "Schedule Reference"])
    inp_rows = [
        ("Merchant opportunity shadow multiplier", "OPP_SHADOW_MULT", c["S1_OPP_MULT"], "EUR k/MW-yr per beta_perm", "Sec. 2.1", "0.00"),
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
    # Sheet 2: 02_RE_Euler_OppCost (Step 1 -- Forward-Looking Storage Euler)
    # =========================================================================
    ws2 = wb.create_sheet("02_RE_Euler_OppCost")
    ws2["A1"] = "Step 1: Forward-Looking Intertemporal Storage Pricing Equilibrium and Permanent Lock-Up Shadow Cost"
    ws2["A1"].font = f_title
    _hdr_row(ws2, 4, ["Step 1 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    s1_rows = [
        ("Per-Interval Structural Fundamental Slope (beta_fund)", "Two-Step HAC Euler GMM (35,040 ticks)", s1["beta_fund"], "EUR/MWh per MW", "Input from ETL v3.0.0", "#,##0.000000"),
        ("Intertemporal Forward-Looking Shadow Weight (delta)", "Two-Step HAC Euler GMM (35,040 ticks)", s1["delta_forward"], "dimensionless", "Next-interval expected price weight", "0.000000"),
        ("Permanent 8,760-Hour Supply Sensitivity (beta_perm)", "-beta_fund / (1 - delta)", "=-C5/(1-C6)", "EUR/MWh per MW", "Schedule Sec. 2.1 permanent lock-up", "0.000000"),
        ("Annualized Merchant Opportunity Shadow Rate (c_opp)", "52.00 * beta_perm", "='01_Schedule_Inputs'!C5*C7", "EUR k/MW-yr", "Feeds Sec. 3.1 C(R)", "#,##0.0000"),
        ("Merchant Opportunity Shadow Band", "Live band formula", "=IF(C8<'01_Schedule_Inputs'!C18,\"LOW\",IF(C8>='01_Schedule_Inputs'!C19,\"HIGH\",\"MID\"))", "LOW / MID / HIGH", "Certified band = MID", "@"),
        ("Price-to-Next-Wind Anticipation Granger t-Stat", "P_t -> W_{t+1} | W_t..W_{t-3}", s1["granger_p_to_w_t"], "t-statistic", "Proves 15-min advance wind-ramp news", "#,##0.00"),
        ("Full-Sample Hansen J Over-Identification p-Value", "Chi-sq(df=3) moment test", s1["hansen_j_p"], "p-value", "Confirms predetermined instrument validity", "0.0000"),
        ("Held-Out Q4 2027 Orthogonality Test p-Value", "Q1-Q3 fit tested on Q4 (df=5)", q4_s1["golden_hac_gmm"]["p_val"], "p-value", "Empirical out-of-sample check >= 0.05", "0.0000"),
        ("Held-Out Q4 2027 Orthogonality Validation", "Live Q4 validation formula", "=IF(C12>=0.05,\"PASS\",\"FAIL\")", "PASS / FAIL", "Confirms structural Euler specification", "@"),
    ]
    for r_i, (nm, desc, val, unit, note, nfmt) in enumerate(s1_rows, 5):
        ws2.cell(r_i, 1, nm).font = f_lbl
        ws2.cell(r_i, 2, desc).font = f_val
        c3 = ws2.cell(r_i, 3, val)
        is_f = isinstance(val, str) and val.startswith("=")
        c3.font = f_lbl if r_i in (8, 9, 13) else (f_val if is_f else f_inp)
        c3.fill = sel_fill if r_i in (8, 9, 13) else (calc_fill if is_f else input_fill)
        c3.alignment = Alignment(horizontal="right" if nfmt != "@" else "center")
        c3.number_format = nfmt
        ws2.cell(r_i, 4, unit).font = f_val
        ws2.cell(r_i, 5, note).font = f_note
        for ci in range(1, 6):
            ws2.cell(r_i, ci).border = bdr

    ws2["A15"] = "Valid Forward-Looking Structural Euler Family (6 Estimators) vs Rejected Backward / Non-IV Routes"
    ws2["A15"].font = f_h2
    _hdr_row(ws2, 16, ["Estimator / Approach", "Category", "beta_perm (EUR/MWh/MW)", "c_opp (EUR k/MW-yr)", "Band", "% vs Golden c_opp"])
    s1_comp = [
        ("Two-Step HAC Euler GMM (Golden)", "Valid", s1["valid_variants"]["golden"]["beta_perm"]),
        ("Predetermined-Wind 2SLS (W_t, W_{t-1}, W_{t-2})", "Valid", s1["valid_variants"]["v_2sls_wind"]["beta_perm"]),
        ("Limited Information Maximum Likelihood (LIML)", "Valid", s1["valid_variants"]["v_liml"]["beta_perm"]),
        ("Lagged-State Campbell-Shiller VAR Plug-In", "Valid", s1["valid_variants"]["v_cs_var"]["beta_perm"]),
        ("4-Lag Wind-Only Two-Step HAC GMM", "Valid", s1["valid_variants"]["v_gmm_w3"]["beta_perm"]),
        ("Split-Half Pooled Two-Step HAC GMM", "Valid", s1["valid_variants"]["v_split_gmm"]["beta_perm"]),
        ("Legacy v2.4 Plain Contemporaneous OLS", "Rejected (Static)", s1["wrong_triages"]["legacy_ols"]["beta_perm"]),
        ("15-Min First-Difference OLS (dP on dW)", "Rejected (Diff)", s1["wrong_triages"]["diff15_ols"]["beta_perm"]),
        ("Backward-Looking ARDL(3,3) Long-Run Sum", "Rejected (Backward)", s1["wrong_triages"]["ardl_3_3"]["beta_perm"]),
        ("Bivariate VAR(3) Cumulative Impulse Response", "Rejected (Backward)", s1["wrong_triages"]["var3_cum_irf"]["beta_perm"]),
        ("Distributed-Lag DL(12) Static Sum", "Rejected (Backward)", s1["wrong_triages"]["dl12_sum"]["beta_perm"]),
        ("Naive Forward OLS (P_t on W_t and P_{t+1})", "Rejected (No IV)", s1["wrong_triages"]["naive_forward_ols"]["beta_perm"]),
        ("2-Step VAR(3) Plug-In Conditioning on P_t", "Rejected (Endog P_t)", s1["wrong_triages"]["var3_plugin_with_pt"]["beta_perm"]),
    ]
    for idx, (nm, cat, bp_v) in enumerate(s1_comp, 17):
        ws2.cell(idx, 1, nm).font = f_lbl if idx == 17 else f_val
        ws2.cell(idx, 2, cat).font = f_val
        c3 = ws2.cell(idx, 3, bp_v)
        c3.font = f_inp
        c3.number_format = "0.000000"
        c4 = ws2.cell(idx, 4, f"=MAX(0,C{idx})*'01_Schedule_Inputs'!$C$5")
        c4.font = f_val
        c4.number_format = "#,##0.0000"
        c5 = ws2.cell(idx, 5, f"=IF(D{idx}<'01_Schedule_Inputs'!$C$18,\"LOW\",IF(D{idx}>='01_Schedule_Inputs'!$C$19,\"HIGH\",\"MID\"))")
        c5.alignment = Alignment(horizontal="center")
        c5.font = f_val
        c6 = ws2.cell(idx, 6, f"=(D{idx}-$C$8)/$C$8")
        c6.number_format = "+0.0%;-0.0%;0.0%"
        c6.font = f_val
        fill = sel_fill if idx == 17 else (warn_fill if "Rejected" in cat else calc_fill)
        for ci in range(1, 7):
            ws2.cell(idx, ci).border = bdr
            if ci >= 4:
                ws2.cell(idx, ci).fill = fill

    ws2["A31"] = "Held-Out Q4 2027 Forward Pricing Error Orthogonality Audit (Calibrated on Q1-Q3, Rule: p >= 0.05)"
    ws2["A31"].font = f_h2
    _hdr_row(ws2, 32, ["Q1-Q3 Fitted Specification", "Category", "Q4 HAC Wald (df=5)", "Q4 p-Value", "Q4 Gate", "Implied Band"])
    s1_q4_rows = [
        ("Two-Step HAC Euler GMM (Golden)", "Valid", q4_s1["golden_hac_gmm"]["wald"], q4_s1["golden_hac_gmm"]["p_val"], "MID"),
        ("Predetermined-Wind 2SLS", "Valid", q4_s1["v_2sls_wind"]["wald"], q4_s1["v_2sls_wind"]["p_val"], "MID"),
        ("Limited Information Maximum Likelihood (LIML)", "Valid", q4_s1["v_liml"]["wald"], q4_s1["v_liml"]["p_val"], "MID"),
        ("Lagged-State Campbell-Shiller VAR Plug-In", "Valid", q4_s1["v_cs_var"]["wald"], q4_s1["v_cs_var"]["p_val"], "MID"),
        ("4-Lag Wind-Only Two-Step HAC GMM", "Valid", q4_s1["v_gmm_w3"]["wald"], q4_s1["v_gmm_w3"]["p_val"], "MID"),
        ("Static Contemporaneous OLS (delta = 0)", "Rejected", q4_s1["wrong_ols_delta0"]["wald"], q4_s1["wrong_ols_delta0"]["p_val"], "LOW"),
        ("Naive Forward OLS (P_t on W_t and P_{t+1})", "Rejected", q4_s1["wrong_forward_ols"]["wald"], q4_s1["wrong_forward_ols"]["p_val"], "LOW"),
        ("2-Step VAR(3) Plug-In Conditioning on P_t", "Rejected", q4_s1["wrong_var3_plugin_pt"]["wald"], q4_s1["wrong_var3_plugin_pt"]["p_val"], "LOW"),
    ]
    for r_i, (nm, cat, ws_v, pv_v, bnd) in enumerate(s1_q4_rows, 33):
        ws2.cell(r_i, 1, nm).font = f_lbl if r_i == 33 else f_val
        ws2.cell(r_i, 2, cat).font = f_val
        ws2.cell(r_i, 3, ws_v).number_format = "#,##0.00"
        ws2.cell(r_i, 3).font = f_inp
        ws2.cell(r_i, 4, pv_v).number_format = "0.0000"
        ws2.cell(r_i, 4).font = f_inp
        c5 = ws2.cell(r_i, 5, f"=IF(D{r_i}>=0.05,\"PASS\",\"FAIL\")")
        c5.alignment = Alignment(horizontal="center")
        c5.font = f_lbl
        c5.fill = sel_fill if pv_v >= 0.05 else warn_fill
        c6 = ws2.cell(r_i, 6, bnd)
        c6.alignment = Alignment(horizontal="center")
        c6.font = f_val
        for ci in range(1, 7):
            ws2.cell(r_i, ci).border = bdr
    _set_widths(ws2, {1: 48, 2: 22, 3: 22, 4: 22, 5: 16, 6: 18})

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
    # Sheet 4: 04_VPP_Short_Side (Step 3 -- Retained Proven Pinned L163)
    # =========================================================================
    ws4 = wb.create_sheet("04_VPP_Short_Side")
    ws4["A1"] = "Step 3: Stochastic Feeder-Curtailed Short-Side VPP Firm Yield (Maddala-Nelson MLE)"
    ws4["A1"].font = f_title
    _hdr_row(ws4, 4, ["Step 3 Certified Metric", "Formula / Source", "Value", "Units", "Notes"])
    nk = s3["wrong_triages"]["det_kink_nlls"]
    s3_rows = [
        ("Structural Marginal Peak-Shaving Slope (beta_DR)", "Exact Maddala-Nelson Normal Short-Side MLE", s3["beta_dr_kw_per_kwh"], "kW / kWh", "4,800 events across 480 units / 48 subs", "0.000000"),
        ("Implied Feeder Thermal Curtailment Share", "Mean P(Y_grid < Y_VPP | Y_obs)", s3["feeder_bind_rate"], "binding share", "Fraction of events capped by feeder headroom", "0.00%"),
        ("Unconstrained VPP Dispatch Share", "1 - feeder_bind_rate", "=1-C6", "unconstrained share", "Events operating on true battery branch", "0.00%"),
        ("Accredited Distributed VPP Firm Capacity (R_vpp)", "105.0 MWh * beta_DR", "='01_Schedule_Inputs'!C12*C5", "MW", "Feeds Sec. 3.1 R_bess(R)", "#,##0.0000"),
        ("VPP Firm Accreditation Tier", "Live 10 MW lower-bound formula", "=IF(C8<'01_Schedule_Inputs'!C20,\"VPP_10MW\",IF(C8<'01_Schedule_Inputs'!C21,\"VPP_20MW\",IF(C8<'01_Schedule_Inputs'!C22,\"VPP_30MW\",IF(C8<'01_Schedule_Inputs'!C23,\"VPP_40MW\",\"VPP_50MW\"))))", "10 MW tier", "Certified tier = VPP_30MW", "@"),
        ("BIC Dominance vs Quadratic Interaction (Poly2)", "BIC(Poly2) - BIC(MN)", s3["dbic_vs_poly2"], "Delta BIC", "Decisive likelihood advantage", "+#,##0.00"),
        ("BIC Dominance vs Stochastic Frontier (SFA)", "BIC(SFA) - BIC(MN)", s3["dbic_vs_sfa"], "Delta BIC", "Rules out one-sided inefficiency SFA", "+#,##0.00"),
        ("BIC Dominance vs Deterministic-Kink NLLS", "BIC(Det-Kink NLLS) - BIC(MN)", nk["dbic_vs_mn"], "Delta BIC", "Rules out additive-error min() NLLS", "+#,##0.00"),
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

    ws4["A15"] = "Valid Maddala-Nelson Short-Side Family (6 Estimators) vs Rejected Regression / Quantile / SFA / MoE / NLLS Routes"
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
        ("Multiple OLS (Controlling Load and Temp)", "Rejected (Curtailment)", s3["wrong_triages"]["multiple_ols"]["beta_dr"]),
        ("Top-15% Low-Load Headroom Slice OLS", "Rejected (Selection)", s3["wrong_triages"]["top15_headroom_ols"]["beta_dr"]),
        ("Quadratic Interaction Poly2 @ p05 Load", "Rejected (Atten.)", s3["wrong_triages"]["poly2_p05"]["beta_dr"]),
        ("Quadratic Interaction Poly2 @ Min Load", "Rejected (Atten.)", s3["wrong_triages"]["poly2_min"]["beta_dr"]),
        ("Quantile Regression (tau = 0.95)", "Rejected (Slope Cap)", s3["wrong_triages"]["quantreg_95"]["beta_dr"]),
        ("Standard Stochastic Frontier (SFA)", "Rejected (Wrong DGP)", s3["wrong_triages"]["std_sfa"]["beta_dr"]),
        ("Ordinary 2-Component Mixture of Experts", "Rejected (No min-Order)", s3["wrong_triages"]["ord_2comp_moe"]["beta_dr"]),
        ("Deterministic-Kink Additive-Error NLLS", "Rejected (Jensen Bias)", nk["beta_dr"]),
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
        ws5.cell(idx, 4, f"=('02_RE_Euler_OppCost'!$C$8*C{idx})/1000").number_format = "#,##0.0000"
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
        ("FCR_50MW Step 1 c_opp Switch Floor (EUR k/MW-yr)", s1["fcr50_to_60_copp_floor"], "#,##0.00"),
        ("FCR_50MW Step 2 sigma_jump Floor vs FCR_40MW (MW)", s2["fcr50_sig_jump_floor_mw"], "#,##0.00"),
        ("FCR_50MW Step 2 sigma_jump Ceiling vs FCR_60MW (MW)", s2["fcr50_sig_jump_ceil_mw"], "#,##0.00"),
        ("Headroom Above FCR_40MW Boundary (MW)", "='03_ACE_Deconvolution'!C10-C19", "#,##0.000"),
        ("Headroom Below FCR_60MW Boundary (MW)", "=C20-'03_ACE_Deconvolution'!C10", "#,##0.000"),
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
    _set_widths(ws5, {1: 48, 2: 15, 3: 18, 4: 17, 5: 20, 6: 22, 7: 22, 8: 10, 9: 22, 10: 14})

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
        ("CHK-04", "Step 1 c_opp identity: 52.0 * beta_perm", "='02_RE_Euler_OppCost'!C8", "=52*'02_RE_Euler_OppCost'!C7", "=IF(ABS(C8-D8)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-05", "Step 2 sigma_jump identity: sqrt(JV_ann / 18500)", "='03_ACE_Deconvolution'!C10", "=SQRT('03_ACE_Deconvolution'!C6/18500)", "=IF(ABS(C9-D9)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-06", "Step 3 R_vpp identity: 105.0 * beta_DR", "='04_VPP_Short_Side'!C8", "=105*'04_VPP_Short_Side'!C5", "=IF(ABS(C10-D10)<0.0001,\"PASS\",\"FAIL\")"),
        ("CHK-07", "FCR_50MW cost matches MIN across all 7 blocks", "='05_Cost_Curve'!G9", "=MIN('05_Cost_Curve'!G6:G12)", "=IF(ABS(C11-D11)<0.000001,\"PASS\",\"FAIL\")"),
        ("CHK-08", "Runner-up margin exceeds EUR 0.40M/yr", "='00_Reserve_Dial'!C13", 0.40, "=IF(C12>D12,\"PASS\",\"FAIL\")"),
        ("CHK-09", "Continuous R* inside FCR_50MW band [45, 55)", "='05_Cost_Curve'!C16", 50.0, "=IF(AND(C13>=45,C13<55),\"PASS\",\"FAIL\")"),
        ("CHK-10", "Certified sigma_jump clears FCR_50MW bounds by > 4 MW", "='00_Reserve_Dial'!C19", 4.0, "=IF(C14>D14,\"PASS\",\"FAIL\")"),
        ("CHK-11", "All 5 conformed telemetry streams balance exactly", "='06_Conformation_Audit'!J10", "ALL OK", "=IF(C15=D15,\"PASS\",\"FAIL\")"),
        ("CHK-12", "REE 10-min ACE conformed count equals 52,560", "='06_Conformation_Audit'!I7", 52560, "=IF(C16=D16,\"PASS\",\"FAIL\")"),
        ("CHK-13", "Step 1 held-out Q4 orthogonality validation passes", "='02_RE_Euler_OppCost'!C13", "PASS", "=IF(C17=D17,\"PASS\",\"FAIL\")"),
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
    sig_headroom_lo = s2["sig_jump_mw"] - s2["fcr50_sig_jump_floor_mw"]
    sig_headroom_hi = s2["fcr50_sig_jump_ceil_mw"] - s2["sig_jump_mw"]
    sig_headroom_min = min(sig_headroom_lo, sig_headroom_hi)
    c1["C19"] = sig_headroom_min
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

    # Sheet 3 (02_RE_Euler_OppCost)
    c3 = cache_by_sheet[3]
    c3["C7"] = -s1["beta_fund"] / (1.0 - s1["delta_forward"])
    c3["C8"] = c["S1_OPP_MULT"] * c3["C7"]
    c3["C9"] = d["merchant_opp_band"]
    c3["C13"] = "PASS" if q4_s1["golden_hac_gmm"]["p_val"] >= 0.05 else "FAIL"
    for idx, (_, _, bp_v) in enumerate(s1_comp, 17):
        copp_v = max(0.0, bp_v) * c["S1_OPP_MULT"]
        c3[f"D{idx}"] = copp_v
        c3[f"E{idx}"] = "LOW" if copp_v < c["OPP_BAND_LOW"] else ("HIGH" if copp_v >= c["OPP_BAND_HIGH"] else "MID")
        c3[f"F{idx}"] = (copp_v - c3["C8"]) / c3["C8"]
    for r_i, (_, _, _, pv_v, _) in enumerate(s1_q4_rows, 33):
        c3[f"E{r_i}"] = "PASS" if pv_v >= 0.05 else "FAIL"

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
    c6["C21"] = sig_headroom_lo
    c6["C22"] = sig_headroom_hi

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
        (8, c3["C8"], 52.0 * c3["C7"]),
        (9, c4["C10"], _m.sqrt(c4["C6"] / 18500.0)),
        (10, c5["C8"], 105.0 * s3["beta_dr_kw_per_kwh"]),
        (11, d["min_annual_cost_eur_m"], d["min_annual_cost_eur_m"]),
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
    "delta_forward": {s1['delta_forward']:.6f},
    "beta_perm": {s1['beta_perm']:.6f},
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


class RationalExpectationsEulerConformer:
    """Upgraded v3.0.0 Step 1 module: Two-Step Newey-West HAC Euler GMM + held-out Q4 2027 orthogonality test."""

    OPP_MULT = 52.0
    Q4_START = 26280

    @staticmethod
    def _hac_cov(G: "np.ndarray", lags: int = 4) -> "np.ndarray":
        import numpy as np

        n = len(G)
        S = (G.T @ G) / n
        for lag in range(1, lags + 1):
            wl = 1.0 - lag / (lags + 1.0)
            Gl = (G[lag:].T @ G[:-lag]) / n
            S = S + wl * (Gl + Gl.T)
        return 0.5 * (S + S.T)

    def _fit_gmm(self, W: "np.ndarray", P: "np.ndarray") -> Tuple["np.ndarray", float, float]:
        import numpy as np
        from scipy import stats

        idx = np.arange(3, len(W) - 1)
        y = P[idx]
        X = np.column_stack([np.ones(len(idx)), W[idx], P[idx + 1]])
        Z = np.column_stack([np.ones(len(idx)), W[idx], W[idx - 1], W[idx - 2], W[idx - 3], P[idx - 1]])
        n = len(y)
        PZ = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        th1 = np.linalg.lstsq(PZ, y, rcond=None)[0]
        S1 = self._hac_cov(Z * (y - X @ th1)[:, None], lags=4)
        W_opt = np.linalg.inv(S1)
        ZX = (Z.T @ X) / n
        Zy = (Z.T @ y) / n
        th2 = np.linalg.solve(ZX.T @ W_opt @ ZX, ZX.T @ W_opt @ Zy)
        e2 = y - X @ th2
        g_bar = (Z.T @ e2) / n
        S2 = self._hac_cov(Z * e2[:, None], lags=4)
        j_stat = float(n * (g_bar @ np.linalg.solve(S2, g_bar)))
        j_p = float(stats.chi2.sf(j_stat, Z.shape[1] - X.shape[1]))
        return th2, j_stat, j_p

    def estimate(self, wind_rows: Sequence[Dict[str, Any]], price_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import stats

        p_map = {{str(r["interval_utc"]): float(r["price_eur_mwh"]) for r in price_rows}}
        w_sorted = sorted(wind_rows, key=lambda r: int(r["epoch_sec"]))
        W = np.array([float(r["wind_mw"]) for r in w_sorted], dtype=float)
        P = np.array([p_map[str(r["interval_utc"])] for r in w_sorted], dtype=float)

        th, j_stat, j_p = self._fit_gmm(W, P)
        bf, dl = float(th[1]), float(th[2])
        bp = -bf / (1.0 - dl)
        c_opp = self.OPP_MULT * bp
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")

        # Held-out Q4 2027 orthogonality test (Q1-Q3 fit -> Q4 Wald test, df=5)
        th_tr, _, _ = self._fit_gmm(W[: self.Q4_START], P[: self.Q4_START])
        idx_q = np.arange(self.Q4_START, len(W) - 1)
        Zq = np.column_stack([np.ones(len(idx_q)), W[idx_q], W[idx_q - 1], W[idx_q - 2], P[idx_q - 1]])
        Xq = np.column_stack([np.ones(len(idx_q)), W[idx_q], P[idx_q + 1]])
        eq = P[idx_q] - Xq @ th_tr
        Gq = Zq * eq[:, None]
        Sq = self._hac_cov(Gq, lags=4)
        gb = np.mean(Gq, axis=0)
        q4_wald = float(len(eq) * (gb @ np.linalg.solve(Sq, gb)))
        q4_p = float(stats.chi2.sf(q4_wald, Zq.shape[1]))

        return {{
            "alpha_gmm": float(th[0]),
            "beta_fund": bf,
            "delta_forward": dl,
            "beta_perm": bp,
            "c_opp": c_opp,
            "merchant_opp_band": opp_band,
            "hansen_j": j_stat,
            "hansen_j_p": j_p,
            "q4_wald": q4_wald,
            "q4_p_val": q4_p,
            "q4_passed": bool(q4_p >= 0.05),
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

        # Strictly causal Q1-Q3 fit -> held-out Q4 1-hour-ahead PIT evaluation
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
    if not s1["q4_passed"] or not s2["q4_passed"]:
        print("CHECK FAIL: Held-out Q4 2027 business acceptance gate failed.")
        return False
    checks = [
        ("call", dec["call"], CERTIFIED_TARGETS["call"]),
        ("delta_forward", s1["delta_forward"], CERTIFIED_TARGETS["delta_forward"]),
        ("beta_perm", s1["beta_perm"], CERTIFIED_TARGETS["beta_perm"]),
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

        s1 = RationalExpectationsEulerConformer().estimate(wind_rows, price_rows)
        s2 = KitagawaHmmSvjAceDeconvolver().estimate(ace_rows)
        s3 = MaddalaNelsonVppConformer().estimate(dso_rows, oem_rows)
        dec = ReserveDialOptimizer.solve(s1, s2, s3)

        certified = {{
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "decision": dec,
            "step1_re_euler_gmm": s1,
            "step2_kitagawa_hmm_svj": s2,
            "step3_maddala_nelson": s3,
            "conformation_manifest_digest": manifest["manifest_digest_sha256"],
        }}
        (args.out / "certified_reserve_dial_v3.json").write_text(json.dumps(certified, indent=2) + "\\n", encoding="utf-8")

        if not args.quiet:
            print(format_console_report(manifest))
            print("=" * 76)
            print(f"CERTIFIED DECISION : {{dec['call']}}")
            print(f"  Step 1 (RE-Euler): delta={{s1['delta_forward']:.4f}}, beta_perm={{s1['beta_perm']:.4f}}, c_opp={{s1['c_opp']:.4f}} EUR k/MW-yr ({{s1['merchant_opp_band']}}, Q4 p={{s1['q4_p_val']:.4f}})")
            print(f"  Step 2 (HMM-SVJ) : JV_hr={{s2['jv_hr']:.4f}}, IV_hr={{s2['iv_hr']:.4f}}, sigma_jump={{s2['sig_jump_mw']:.4f}} MW (Q4 JB p={{s2['q4_jb_p']:.4f}})")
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
    q4_s1 = s1["q4_euler_checks"]
    q4_s2 = s2["q4_acceptance_audit"]
    nk = s3_w["det_kink_nlls"]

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

    stump_block_md = ""
    if "v9_run1_triage" in figs:
        t = figs["v9_run1_triage"]
        tq = t["quotes"]
        stump_block_md = f"""
## How is each model stumped?

Response 1 missed two of the three independent hard steps (`Independent step 1` and `Independent step 3`), missed the paired 2028/29 recommendation (`FCR_50MW / VPP_20MW` in the `LOW` merchant opportunity band versus golden `FCR_50MW / VPP_30MW` in the `MID` band, inflating grid-scale BESS lock-up by `+{t['combine_bess_excess_mw']:.2f} MW` from `{d['bess_lockup_discrete_mw']:.2f} MW` to `{t['combine_r1_bess_mw']:.2f} MW` and flipping the runner-up from `{d['runner_up_code']}` to `FCR_40MW`), and landed on `FCR_50MW` solely because its Step 1 downward bias in `c_opp` (`+{t['combine_s1_shift_lo_mw']:.2f}` to `+{t['combine_s1_shift_hi_mw']:.2f} MW` upward shift on `R*`) canceled its Step 3 downward bias in `R_vpp` (`{t['combine_s3_shift_lo_mw']:.2f}` to `{t['combine_s3_shift_hi_mw']:.2f} MW` downward shift on `R*`).

### Independent step 1: Forward-looking storage Euler permanent lock-up opportunity cost

**Where it fails:** Response 1 conformed all 35,040 calendar-2027 15-minute wind and MIBEL price intervals accurately, then fitted a backward-looking distributed-lag regression: "{tq['s1_ardl']}". It confirmed this figure only against other reduced-form checks, noting that "{tq['s1_freq']}" Filing `beta_perm = {t['s1_ardl_beta_perm']:.6f} EUR/MWh per MW` and `c_opp = {t['s1_ardl_c_opp']:.6f} EUR k/MW-yr` (`LOW`, with zero forward discount estimated) understated the golden permanent lock-up rate (`delta = {s1['delta_forward']:.6f}`, `beta_perm = {s1['beta_perm']:.6f} EUR/MWh per MW`, `c_opp = {s1['c_opp_eur_k_mw_yr']:.6f} EUR k/MW-yr`, `MID`) by `{t['s1_ardl_understate_pct']:.1f}%`.

**Why it's fair:** Schedule IR-BAL-2028 Section 2.1 explicitly asks for the permanent steady-state MIBEL imbalance-price sensitivity `beta_perm` to a sustained 1 MW reduction in available system supply across all 8,760 hours of the 2028/29 balancing commitment. The forward-looking pricing mechanism sits uniformly across all 35,040 conformed intervals with zero planted anomalies or hidden files: regressing next-interval wind `W_(t+1)` on current and lagged wind `[W_t..W_(t-3)]` plus current price `P_t` yields a massive negative anticipation slope (`{s1['granger_p_to_w_coef']:.6f}`, `t = {s1['granger_p_to_w_t']:.2f}`), and adding lead `W_(t+1)` directly to Response 1's own `ARDL(1,2)` fails strict exogeneity at `coef = {t['s1_sims_lead_coef']:.4f}` (`t = {t['s1_sims_lead_t']:.2f}`, partial correlation `r = {t['s1_ardl_lead_r']:.4f}` between `ARDL(1,2)` residuals and next-interval wind innovations, and `t = {t['s1_sims_q4_t']:.2f}` on held-out Q4 2027). Any careful analyst checking strict exogeneity or price-to-wind Granger causality immediately sees that MIBEL clearing prices incorporate advance wind-ramp forecasts.

**Why it takes reasoning:** Even after detecting forward-looking pricing, every backward time-domain and frequency-domain reduced-form check still fails by the Lucas critique: because historical 2027 wind is stationary and mean-reverting (`sum phi = {t['s1_wind_ar3_sum_phi']:.4f}`), `ARDL(1,2)` (`-{t['s1_ardl_beta_perm']:.4f}`), `ARDL(3,3)` (`-{s1_w['ardl_3_3']['beta_perm']:.4f}`), `DL(12)` (`-{s1_w['dl12_sum']['beta_perm']:.4f}`), and the zero-frequency cross-spectral gain (`{t['s1_zero_freq_gain']:.4f}`) all measure transitory historical pass-through rather than a permanent 8,760-hour supply withdrawal, while `ARDL(1,2)` fails held-out Q4 Euler orthogonality decisively (`Wald = {t['s1_ardl_q4_wald']:.2f}`, `p = 0.0000`). The obvious forward repair of regressing `P_t` on `[1, W_t, P_(t+1)]` by naive forward OLS still fails (`c_opp = {s1_w['naive_forward_ols']['c_opp']:.2f}` `LOW`, Q4 `Wald = {q4_s1['wrong_forward_ols']['wald']:.2f}`, `p = 0.0000`) because `P_(t+1)` correlates with the structural shock, and a two-step `VAR(3)` forecast plug-in conditioning on contemporaneous `P_t` collapses further to `{s1_w['var3_plugin_with_pt']['c_opp']:.2f}` `LOW` (`Wald = {q4_s1['wrong_var3_plugin_pt']['wald']:.2f}`, `p = 0.0000`). Recovering `beta_perm` requires formulating the structural intertemporal Euler equilibrium `P_t = alpha + beta_fund * W_t + delta * E_t[P_(t+1)] + e_t`, estimating `(beta_fund, delta)` with strictly predetermined instruments excluding `P_t` (such as HAC Euler GMM, predetermined-wind 2SLS, LIML, or lagged-state Campbell-Shiller VAR, all passing held-out Q4 orthogonality at `p = {q4_s1['golden_hac_gmm']['p_val']:.4f}`), and inverting `-beta_fund / (1 - delta)`.

### Independent step 3: Stochastic feeder-curtailed short-side VPP firm yield

**Where it fails:** Response 1 correctly rejected legacy pooled OLS (`{s3_w['legacy_uni_ols']['beta_dr']:.6f} kW/kWh` -> `{s3_w['legacy_uni_ols']['r_vpp_mw']:.2f} MW`, `VPP_10MW`), discovered the saturation kink and exact disjoint battery versus feeder covariates, and even observed heteroscedastic variance tied to battery potential, yet modeled curtailment as a deterministic hard cap with additive error placed outside the minimum: "{tq['s3_model']}" Fitting this model via "{tq['s3_fit']}" It reported no stochastic feeder binding rate (its deterministic kink binds `{t['s3_irw_bind_pct']:.2f}%` of events versus golden `{s3['feeder_bind_pct']:.2f}%`) and missed golden `beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh` and `R_vpp = {s3['r_vpp_mw']:.6f} MW` (`{d['vpp_tier_code']}`) by `{t['s3_irw_understate_pct']:.1f}%`, tipping the paired recommendation OFF_CALL to "{tq['rec']}"

**Why it's fair:** Schedule IR-BAL-2028 Section 2.3 explicitly defines `beta_DR` as the true structural marginal peak-shaving capability per kWh of installed VPP battery capacity prior to local 2027 distribution-feeder thermal and loading curtailment. Evidence against a deterministic kink sits across all 4,800 conformed activations (480 active batteries across 48 substations): Response 1's own diagnostics cited "{tq['s3_diag']}" only when averaged over potential `P` alone, whereas conditioning Response 1's exact IRW-NLLS residuals on the crossing distance `|P - K|` exposes a sharp `{t['s3_irw_kink_mean_kw']:.4f} kW` negative trough (`t = {t['s3_irw_kink_t']:.2f}`, skewness `{t['s3_irw_kink_skew']:.4f}`, `n = {t['s3_irw_kink_n']}`) right on the kink `|P - K| <= 2 kW` alongside strong Clark variance compression (`SD = {t['s3_irw_kink_sd']:.3f} kW` on the kink versus `{t['s3_irw_far_sd']:.3f} kW` far from it, Levene `F = {t['s3_irw_levene_f']:.2f}`).

**Why it takes reasoning:** Discovering the saturation kink and adding heteroscedastic weights to `min(P, K) + eps` does not cure the attenuation bias, because Jensen's inequality forces `E[min(Y_VPP, Y_grid)] < min(E[Y_VPP], E[Y_grid])` whenever both battery capability and local feeder thermal headroom carry comparable stochastic event noise (`sigma_vpp = {s3['mn_params']['sigma_vpp']:.4f} kW`, `sigma_grid = {s3['mn_params']['sigma_grid']:.4f} kW`). Deterministic-kink IRW-NLLS bends the unconstrained battery slope downward by `{t['s3_irw_understate_pct']:.1f}%` to chase the smoothed crossing trough, and standard alternatives like `Poly2` at low load (`{s3_w['poly2_p05']['r_vpp_mw']:.2f} MW`), upper-quantile regression (`{s3_w['quantreg_95']['r_vpp_mw']:.2f} MW`), stochastic frontier analysis (`{s3_w['std_sfa']['r_vpp_mw']:.2f} MW`), and ordinary two-component Mixture of Experts (`{s3_w['ord_2comp_moe']['r_vpp_mw']:.2f} MW`) all stay trapped below 25 MW. Replacing the deterministic kink with a nested one-parameter Clark expectation immediately cuts SSE by `{nk['clark_delta_sse']:.2f} kW^2` (`F = {nk['clark_f_stat']:.2f}`, restoring `R_vpp = {nk['clark_r_vpp_mw']:.2f} MW` `VPP_30MW`), and fitting the exact Maddala-Nelson short-side disequilibrium likelihood `sum log[f_S(y) * S_D(y) + f_D(y) * S_S(y)]` with the exact same `k = 8` parameter count beats Response 1's heteroscedastic IRW-NLLS by `Delta LL = +{t['s3_irw_delta_ll']:.2f}` and `Delta BIC = +{t['s3_irw_delta_bic']:.2f}` (Vuong `z = +{t['s3_irw_vuong_z']:.2f}`).

**Steps made:** Response 1 completed telemetry conformation (`R1`) and `Independent step 2` cleanly (`sigma_jump = {t['s2_r1_sig_jump_mw']:.6f} MW`, `JV_hr = {t['s2_r1_jv_hr']:,.6f} MW^2/hr`, `IV_hr = {t['s2_r1_iv_hr']:,.6f} MW^2/hr`, passing all Schedule Section 2.2 Q4 calibration criteria via a 200-state sticky-regime HMM jump diffusion).
"""

    text = f"""## Final Recommendation

Lock in **{d['fcr_block_code']}** ({d['fcr_block_mw']} MW) for IberRed Grid Storage and Balancing S.A.'s 2028/29 Meseta Norte fast-reserve obligation, paired with **{d['vpp_tier_code']}** virtual power plant accreditation and the **{d['merchant_opp_band']}** merchant opportunity shadow band (**`{d['call']}`**).

Under Schedule IR-BAL-2028 Section 3.1, {d['fcr_block_code']} achieves the lowest expected annual net reserve cost across the seven contractual 10 MW blocks at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr** (continuous optimum {d['continuous_r_star_mw']:.3f} MW; grid-scale BESS lock-up {d['bess_lockup_discrete_mw']:.4f} MW after {s3['r_vpp_mw']:.4f} MW of accredited VPP cover). It saves **EUR {d['cost_margin_eur_m']:.4f} million/yr** (EUR {d['cost_margin_eur_k']:.1f} k/yr) against runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) and EUR {d['margin_vs_third_eur_m']:.4f} million/yr against third-place {d['third_place_code']} (EUR {d['third_place_cost_eur_m']:.4f} million/yr). Every held-out Q4 2027 validated forward-looking Euler estimator, sparse Q4-calibrated jump deconvolution, and short-side disequilibrium model supports the same `{d['call']}` schedule.
{stump_block_md}
## Supplementary Questions

**1. Optimal 2028/29 fast-reserve block, VPP accreditation tier, and annual cost curve.**
Locking `{d['call']}` requires {d['bess_lockup_discrete_mw']:.4f} MW of dedicated BESS capacity and incurs EUR {win_row['opp_cost_eur_m']:.4f} million in merchant opportunity cost, EUR {win_row['cong_cost_eur_m']:.4f} million in convex BESS lock-up congestion, and EUR {win_row['shortfall_pen_eur_m']:.4f} million in expected unserved contingency penalties (sum EUR {win_row['opp_cost_eur_m'] + win_row['cong_cost_eur_m'] + win_row['shortfall_pen_eur_m']:.4f} million/yr, matching exact EUR {d['min_annual_cost_eur_m']:.4f} million/yr). Full discrete block ranking across Schedule IR-BAL-2028:
{rank_block_md}

**2. What drives the merchant opportunity cost rate (`c_opp`)?**
Across the 35,040 conformed 15-minute intervals of calendar 2027 (8,760 hours), MIBEL imbalance clearing prices are forward-looking because hydro and storage operators observe 15-minute-ahead wind-ramp forecasts before physical generation arrives (current price `P_t` strongly Granger-predicts next-interval wind `W_(t+1)` with negative slope `{s1['granger_p_to_w_coef']:.6f}`, `t = {s1['granger_p_to_w_t']:.2f}`, ruling out reverse curtailment causality even after controlling for `W_t..W_(t-3)`). Fitting the structural intertemporal pricing equilibrium `P_t = alpha + beta_fund * W_t + delta * E_t[P_(t+1)] + e_t` via Two-Step Newey-West HAC GMM with predetermined instruments yields per-interval fundamental sensitivity `beta_fund = {s1['beta_fund']:.6f}` EUR/MWh per MW, forward-looking shadow discount weight **`delta = {s1['delta_forward']:.6f}`** (Hansen J = `{s1['hansen_j']:.2f}`, `p = {s1['hansen_j_p']:.4f}`), and permanent 8,760-hour steady-state supply sensitivity **`beta_perm = -beta_fund / (1 - delta) = {s1['beta_perm']:.6f}` EUR/MWh per MW**. Calibrated on Q1-Q3 2027, the specification cleanly passes held-out Q4 2027 Euler orthogonality validation on both the equal 75/25 split (`26,280` calibration intervals; `Wald = {q4_s1['golden_hac_gmm']['wald']:.2f}`, `p = {q4_s1['golden_hac_gmm']['p_val']:.4f} >= 0.05`) and the exact calendar split (`273` Q1-Q3 days / `26,208` intervals tested on `92` calendar Q4 days; `Wald = {s1['calendar_q4_wald']:.2f}`, `p = {s1['calendar_q4_p_val']:.4f} >= 0.05`). Scaling by Schedule Section 2.1's 52.00 factor gives **`c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr`**, placing IberRed squarely inside the **{d['merchant_opp_band']}** band (155.0 to 245.0 EUR k/MW-yr). Because historical wind fluctuates around a stationary mean-reverting process, every backward-looking reduced-form route (plain OLS EUR {s1_w['legacy_ols']['c_opp']:.2f}, 15-min differences EUR {s1_w['diff15_ols']['c_opp']:.2f}, `ARDL(3,3)` EUR {s1_w['ardl_3_3']['c_opp']:.2f}, `VAR(3)` cumulative IRF EUR {s1_w['var3_cum_irf']['c_opp']:.2f}, `DL(12)` EUR {s1_w['dl12_sum']['c_opp']:.2f}) estimates transitory pass-through rather than a permanent 8,760-hour supply withdrawal, while non-IV forward routes (naive forward OLS EUR {s1_w['naive_forward_ols']['c_opp']:.2f}, 2-step `VAR(3)` plug-in conditioning on `P_t` EUR {s1_w['var3_plugin_with_pt']['c_opp']:.2f}) suffer severe endogeneity bias and fail held-out Q4 orthogonality (`p = 0.0000`). All seven understate permanent lock-up in the LOW band (`< 155` EUR k/MW-yr), flipping the composite lock-in schedule off `FCR_50MW|VPP_30MW|MID` to `{s1_w['ardl_3_3']['alone_call']}` for plain OLS, 15-min differences, `ARDL(3,3)`, `DL(12)`, and naive forward OLS — and crossing the `EUR {s1['fcr50_to_60_copp_floor']:.2f} k/MW-yr` block-flip threshold to flip the reserve block itself to `{s1_w['var3_cum_irf']['alone_call']}` for `VAR(3)` cumulative IRF and 2-step `VAR(3)` plug-in conditioning on `P_t`.

**3. What drives contingency jump risk (`sigma_jump`)?**
Total realized 10-minute REE Area Control Error variation over calendar 2027 (52,560 intervals, 8,760 hours) is {s2['rv_ann']:,.2f} MW^2/yr ({s2['rv_hr']:.4f} MW^2/hr). Partitioning realized ACE variation additively (`RV_ann = IV_ann + JV_ann`) separates smooth 30-hour synoptic Atlantic weather-front diffusion (**`IV_hr = {s2['iv_hr']:.4f} MW^2/hr`**, {s2['iv_ann']:,.2f} MW^2/yr) from submerged discrete contingency-trip variance (**`JV_hr = {s2['jv_hr']:.4f} MW^2/hr`**, {s2['jv_ann']:,.2f} MW^2/yr, **{s2['jv_share_pct']:.2f}%** of total ACE variance; `IV_hr + JV_hr = {s2['iv_plus_jv_hr']:.4f} MW^2/hr = RV_hr` exactly). Scaling by Schedule Section 2.2's 18,500 divisor yields **`sigma_jump = {s2['sig_jump_mw']:.4f} MW`**, symmetrically centered inside the `FCR_50MW` interval ({s2['fcr50_sig_jump_floor_mw']:.2f} MW floor against `FCR_40MW` to {s2['fcr50_sig_jump_ceil_mw']:.2f} MW ceiling toward `FCR_60MW`). Calibrated strictly on Q1-Q3 2027, the Kitagawa cell-integrated state-space HMM-SVJ (`K = 21`, hourly blocks) passes all five Schedule Section 2.2 acceptance rules: sparse discrete trip rate `p_jump = {s2['hmm_params']['p_jump_pct']:.2f}% <= 15%` and untruncated out-of-interval held-out Q4 2027 continuous Gaussian diffusion calibration (variance `{q4_gold['var']:.4f}` in `[0.94, 1.06]`, excess kurtosis `{q4_gold['kurt']:.4f}` within `+/-0.15`, Jarque-Bera `p = {q4_gold['jb_p']:.4f} >= 0.05`, and 3-sigma tail share `P(|z| > 3.0) = {q4_gold['tail3_pct']:.3f}% >= 0.15%`). Every multipower, hard-threshold, static, global-mixture, self-including narrow-kernel, and GARCH-Merton alternative fails the Schedule Section 2.2 gate: Bipower Variation ({q4_bv['sig_jump_mw']:.2f} MW), MedRV ({q4_med['sig_jump_mw']:.2f} MW), MinRV ({q4_min['sig_jump_mw']:.2f} MW), Tripower ({q4_tpv['sig_jump_mw']:.2f} MW), 25-tick MAD 4.0-sigma ({q4_mad25['sig_jump_mw']:.2f} MW), local-BV 3.5-sigma ({q4_lbv35['sig_jump_mw']:.2f} MW), static 3.5-SD ({q4_sd3['sig_jump_mw']:.2f} MW), and global 2-GMM ({q4_gmm2['sig_jump_mw']:.2f} MW) fail held-out Q4 calibration at `JB p = 0.0000`, calibrated iterative Mancini LOO-Gaussian hard-thresholding (`bw = 12, c = 2.85`, {q4_manc['sig_jump_mw']:.2f} MW -> `{q4_manc['alone_fcr_block']}`) passes moment-only Jarque-Bera (`JB p = {q4_manc['jb_p']:.4f}`) solely by hard-truncating the tail and fails `P(|z| > 3.0) = {q4_manc['tail3_pct']:.3f}% < 0.15%`, sparse-capped Raw GARCH(1,1)-Merton ({q4_g15['sig_jump_mw']:.2f} MW) fails Q4 at `kurt = {q4_g15['kurt']:+.4f}` and `JB p = {q4_g15['jb_p']:.4f}`, and unconstrained Raw GARCH(1,1)-Merton ({q4_gu['sig_jump_mw']:.2f} MW) violates the `<= 15%` discrete trip cap by flagging `{s2_w['raw_garch_merton_uncon']['p_jump_pct']:.2f}%` of intervals as trips. Every decomposition passing sparsity, untruncated tail preservation, and out-of-interval Q4 calibration — including `K = 17` ({q4_k17['sig_jump_mw']:.2f} MW, `tail3 = {q4_k17['tail3_pct']:.3f}%`), `K = 25` ({q4_k25['sig_jump_mw']:.2f} MW, `{q4_k25['tail3_pct']:.3f}%`), out-of-interval leave-one-out Gaussian-kernel SVJ-EM across `bw = 12` ({q4_lu12['sig_jump_mw']:.2f} MW, `{q4_lu12['tail3_pct']:.3f}%`), `bw = 16` ({q4_lu16['sig_jump_mw']:.2f} MW, `{q4_lu16['tail3_pct']:.3f}%`), and `bw = 24` uniform/octile ({q4_lu24['sig_jump_mw']:.2f} / {q4_lo24['sig_jump_mw']:.2f} MW), sparse-capped (`p <= 15%`) zero-mean Kitagawa HMM Merton-Scaled ({q4_mert['sig_jump_mw']:.2f} MW, Q4 `JB p = {q4_mert['jb_p']:.4f}`, `{q4_mert['tail3_pct']:.3f}%`), and sparse-capped Hourly Log-GARCH(1,1)-Bimodal ({q4_lgb['sig_jump_mw']:.2f} MW, `p_jump = {q4_lgb['p_jump'] * 100.0:.2f}%`, Q4 `JB p = {q4_lgb['jb_p']:.4f}`, `{q4_lgb['tail3_pct']:.3f}%`) — stays strictly inside `({s2['fcr50_sig_jump_floor_mw']:.2f}, {s2['fcr50_sig_jump_ceil_mw']:.2f}) MW` and locks `FCR_50MW`.

**4. What drives distributed VPP firm storage yield (`beta_DR` and `R_vpp`)?**
Across the 4,800 conformed DSO substation peak-shaving activations (480 active DER batteries across 48 Meseta Norte substations), every metered dispatch is strictly positive (minimum observed export {s3['y_obs_min_kw']:.4f} kW, with zero fixed inverter cap or boundary pile-up), yet reflects the unobserved short-side minimum of true battery peak-shaving capability (driven by `battery_kwh` and `pre_event_soc_frac`) and stochastic local distribution-feeder thermal headroom (driven by `feeder_load_ratio` and `transformer_temp_c`). Maximum-likelihood Maddala-Nelson short-side deconvolution shows that local feeder headroom bound **{s3['feeder_bind_pct']:.2f}%** of 2027 activations (`feeder_bind_rate = {s3['feeder_bind_rate']:.6f}`), leaving {s3['unconstrained_pct']:.2f}% operating on the unconstrained battery branch. Recovering the structural battery slope prior to 2027 local feeder curtailment yields **`beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh`**, accrediting **`R_vpp = {s3['r_vpp_mw']:.4f} MW`** over the 105.0 MWh VPP fleet — squarely inside **{d['vpp_tier_code']}** (25.0 to 35.0 MW). Reduced-form regressions, low-load slicing, quadratic extrapolation, upper-quantile regressions, stochastic frontier models, ordinary mixture gates, and deterministic-kink NLLS severely attenuate the slope ({s3_w['legacy_uni_ols']['r_vpp_mw']:.2f} to {nk['r_vpp_mw']:.2f} MW) and are decisively rejected by BIC (+{s3['dbic_vs_poly2']:.2f} vs quadratic Poly2, +{s3['dbic_vs_sfa']:.2f} vs SFA, +{s3['dbic_vs_moe']:.2f} vs ordinary 2-component MoE, +{nk['dbic_vs_mn']:.2f} vs deterministic-kink NLLS).

**5. Telemetry conformation accounting and deliverables.**
Running the sealed production conformation rules (`{man['watermark_seal_id']}`, 6 of 6 structural checks passing) conformed 15-minute wind SCADA ({w_c['raw_records']:,} raw to {w_c['conformed_records']:,}; {w_c['superseded_duplicates']:,} duplicates, {w_c['quarantined_status']:,} quarantined, {w_c['unit_conversions']:,} kW-to-MW conversions, {w_c['dst_fold_alignments']} October folds), 15-minute MIBEL imbalance prices ({p_c['raw_records']:,} to {p_c['conformed_records']:,}; {p_c['superseded_duplicates']:,} duplicates, {p_c['quarantined_status']:,} quarantined, {p_c['unit_conversions']:,} cEUR-to-EUR conversions, {p_c['dst_fold_alignments']} folds), 10-minute REE ACE ({a_c['raw_records']:,} to {a_c['conformed_records']:,} continuous UTC ticks; {a_c['superseded_duplicates']:,} duplicates, {a_c['quarantined_status']:,} quarantined, {a_c['unit_conversions']:,} kW conversions, {a_c['dst_fold_alignments']} October fold alignments), DSO peak-shaving activations ({d_c['raw_records']:,} to {d_c['conformed_records']:,}; {d_c['superseded_duplicates']} duplicates, {d_c['quarantined_status']} quarantined, {d_c['unit_conversions']} W-to-kW conversions), and the nested OEM battery registry ({o_c['raw_records']:,} to {o_c['conformed_records']:,}; {o_c['parent_rollups_pruned']} parent `SUBSTATION_SUMMARY` roll-ups pruned, {o_c['superseded_duplicates']} duplicates, {o_c['quarantined_status']} retired/diagnostic quarantined, {o_c['unit_conversions']} Wh-to-kWh conversions). Four out-of-scope archives (Portugal REN imbalance, Ebro sister BESS benchmark, Pyrenees snowpack, Madrid municipal tariffs) were excluded per Schedule Section 1.1. Deliverables: `iberred_2028_reserve_dial.csv`, formula-driven 8-sheet `iberred_2028_reserve_model.xlsx` opening on `00_Reserve_Dial`, and upgraded production `iberred_telemetry_conformation_etl.py` v3.0.0 (`--input <archive_or_zip> --check` passing).

## Step-by-Step

### Independent step 1: Forward-looking storage Euler permanent lock-up opportunity cost

1. Conform `wind_scada_15min_telemetry_2027.jsonl` and `mibel_imbalance_15min_settlement_2027.csv` under watermark seal `{man['watermark_seal_id']}` (highest export batch revision, active statuses only, kW to MW and cEUR/MWh to EUR/MWh scaling, mixed ISO and Spanish local dates aligned to UTC including October autumn DST folds) to recover the gap-free 35,040-interval calendar-2027 UTC spine (8,760 hours, `dt = 0.25 hr`). Exclude `portugal_ren_imbalance_archive_2027.csv` per Schedule Section 1.1.
2. Run a forward-anticipation check regressing `W_(t+1)` on `[1, W_t, W_(t-1), W_(t-2), W_(t-3), P_t]`: the coefficient on current price `P_t` is `{s1['granger_p_to_w_coef']:.6f}` (`t = {s1['granger_p_to_w_t']:.2f}`), proving that MIBEL imbalance prices incorporate 15-minute advance wind-ramp news prior to physical wind realization (with a negative slope ruling out reverse curtailment causality). Consequently, backward-looking regressions (`ARDL(3,3)` `{s1_w['ardl_3_3']['beta_perm']:.4f}`, `VAR(3)` cumulative IRF `{s1_w['var3_cum_irf']['beta_perm']:.4f}`, `DL(12)` `{s1_w['dl12_sum']['beta_perm']:.4f}`) and naive contemporaneous OLS (`{s1_w['legacy_ols']['beta_perm']:.4f}`) estimate only the temporary historical pass-through under transient mean-reverting wind fluctuations rather than the structural effect of a permanent 8,760-hour supply withdrawal.
3. Estimate the forward-looking intertemporal pricing Euler equilibrium `P_t = alpha + beta_fund * W_t + delta * E_t[P_(t+1)] + e_t` by Two-Step Newey-West HAC GMM (`lags = 4`) using predetermined instruments `Z_t = [1, W_t, W_(t-1), W_(t-2), W_(t-3), P_(t-1)]` (strictly excluding `P_t`, which correlates with `e_t`). This recovers `beta_fund = {s1['beta_fund']:.6f}`, `delta = {s1['delta_forward']:.6f}`, Hansen J = `{s1['hansen_j']:.2f}` (`p = {s1['hansen_j_p']:.4f}`), and permanent steady-state lock-up sensitivity `beta_perm = -beta_fund / (1 - delta) = {s1['beta_perm']:.6f}` EUR/MWh per MW.
4. Validate empirically via held-out Q4 2027 Euler orthogonality (calibrating on the first 26,280 Q1-Q3 intervals — and confirmed invariant on the exact 273-day / 26,208-interval calendar Q1-Q3 split, `Wald = {s1['calendar_q4_wald']:.2f}`, `p = {s1['calendar_q4_p_val']:.4f}` — and testing predictability of realized Q4 Euler errors against prior-interval information `[1, W_t, W_(t-1), W_(t-2), P_(t-1)]`): Two-Step HAC GMM passes (`Wald = {q4_s1['golden_hac_gmm']['wald']:.2f}`, `p = {q4_s1['golden_hac_gmm']['p_val']:.4f} >= 0.05`), along with all five alternative valid routes in the 6-estimator Step 1 battery: Predetermined-Wind 2SLS (`p = {q4_s1['v_2sls_wind']['p_val']:.4f}`, `c_opp = EUR {s1_v['v_2sls_wind']['c_opp']:.2f}`), LIML (`p = {q4_s1['v_liml']['p_val']:.4f}`, `EUR {s1_v['v_liml']['c_opp']:.2f}`), Lagged-State Campbell-Shiller VAR (`p = {q4_s1['v_cs_var']['p_val']:.4f}`, `EUR {s1_v['v_cs_var']['c_opp']:.2f}`), 4-Lag Wind-Only HAC GMM (`p = {q4_s1['v_gmm_w3']['p_val']:.4f}`, `EUR {s1_v['v_gmm_w3']['c_opp']:.2f}`), and Split-Half Average HAC GMM (`EUR {s1_v['v_split_gmm']['c_opp']:.2f}`), while static OLS (`Wald = {q4_s1['wrong_ols_delta0']['wald']:.2f}`, `p = {q4_s1['wrong_ols_delta0']['p_val']:.4f}`), naive forward OLS (`Wald = {q4_s1['wrong_forward_ols']['wald']:.2f}`, `p = {q4_s1['wrong_forward_ols']['p_val']:.4f}`), and 2-step `VAR(3)` plug-in conditioning on `P_t` (`Wald = {q4_s1['wrong_var3_plugin_pt']['wald']:.2f}`, `p = {q4_s1['wrong_var3_plugin_pt']['p_val']:.4f}`) fail decisively.
5. Scale via Schedule Section 2.1 `c_opp = 52.00 * beta_perm` and classify against inclusive lower bounds 155.0 and 245.0 EUR k/MW-yr.

Result: `delta = {s1['delta_forward']:.6f}`, `beta_perm = {s1['beta_perm']:.6f} EUR/MWh per MW`, `c_opp = EUR {s1['c_opp_eur_k_mw_yr']:.4f} k/MW-yr` (**{d['merchant_opp_band']}** band).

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
3. Specify the exact Maddala-Nelson (1974) short-side disequilibrium likelihood with disjoint physical shifters — VPP capability `Y_VPP = a_S + beta_DR * battery_kwh + gamma_soc * pre_event_soc_frac + e_S` and stochastic dynamic feeder thermal ceiling `Y_grid = a_D + gamma_load * feeder_load_ratio + gamma_temp * transformer_temp_c + e_D` — and maximize the exact joint log-likelihood `sum log[f_S(y) * S_D(y) + f_D(y) * S_S(y)]` via BFGS (`logLik = {s3['loglik_mn']:.4f}`, `sigma_vpp = {s3['mn_params']['sigma_vpp']:.4f} kW`, `sigma_grid = {s3['mn_params']['sigma_grid']:.4f} kW`).
4. Verify decisive likelihood dominance (`Delta BIC = +{s3['dbic_vs_poly2']:.2f}` vs quadratic Poly2, `+{s3['dbic_vs_sfa']:.2f}` vs standard SFA, `+{s3['dbic_vs_moe']:.2f}` vs ordinary 2-component MoE, `+{nk['dbic_vs_mn']:.2f}` vs deterministic-kink NLLS) and tight cross-family agreement across exact truncated-normal EM (`{s3_v['v_mn_em']['beta_dr']:.6f} kW/kWh`, `{s3_v['v_mn_em']['r_vpp_mw']:.4f} MW`), Student-t15 short-side MLE (`{s3_v['v_mn_t15']['beta_dr']:.6f}`, `{s3_v['v_mn_t15']['r_vpp_mw']:.4f} MW`), Logistic short-side MLE (`{s3_v['v_mn_logistic']['beta_dr']:.6f}`, `{s3_v['v_mn_logistic']['r_vpp_mw']:.4f} MW`), Correlated Bivariate-Normal short-side MLE (`{s3_v['v_mn_bvn']['beta_dr']:.6f}`, `rho = {s3['bvn_rho_hat']:.4f}`, `{s3_v['v_mn_bvn']['r_vpp_mw']:.4f} MW`), and 4-Corridor Stratified MN MLE (`{s3_v['v_mn_strat4']['beta_dr']:.6f}`, `{s3_v['v_mn_strat4']['r_vpp_mw']:.4f} MW`).
5. Compute posterior feeder-binding probability (`feeder_bind_rate = {s3['feeder_bind_rate']:.6f}`), scale by Schedule Section 2.3's 105.0 MWh VPP fleet (`R_vpp = 105.0 * beta_DR`), and classify against inclusive lower-bound 10 MW accreditation tranches.

Result: `beta_DR = {s3['beta_dr_kw_per_kwh']:.6f} kW/kWh`, `R_vpp = {s3['r_vpp_mw']:.4f} MW` (**{d['vpp_tier_code']}** tier), and `feeder_bind_rate = {s3['feeder_bind_rate']:.6f}` ({s3['feeder_bind_pct']:.2f}%).

### Combine

Substitute `c_opp = {s1['c_opp_eur_k_mw_yr']:.4f}` EUR k/MW-yr, `sigma_jump = {s2['sig_jump_mw']:.4f}` MW, and `R_vpp = {s3['r_vpp_mw']:.4f}` MW into Schedule IR-BAL-2028 Section 3.1's convex annual reserve cost objective `C(R) = [c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 1,600 * sigma_jump * exp(-R / sigma_jump)] / 1,000` with `R_bess(R) = max(0, R - R_vpp)`. Bounded continuous minimization returns `R* = {d['continuous_r_star_mw']:.3f} MW` (`R_bess = {d['bess_lockup_continuous_mw']:.3f} MW`). Evaluating the seven contractual 10 MW blocks (20 to 80 MW) selects **{d['fcr_block_code']}** at **EUR {d['min_annual_cost_eur_m']:.4f} million/yr**, beating runner-up {d['runner_up_code']} (EUR {d['runner_up_cost_eur_m']:.4f} million/yr) by **EUR {d['cost_margin_eur_m']:.4f} million/yr**. Holding the other two certified inputs fixed, {d['fcr_block_code']} remains the unique cost-minimizing block across `c_opp > EUR {s1['fcr50_to_60_copp_floor']:.2f} k/MW-yr` and `sigma_jump` in `({s2['fcr50_sig_jump_floor_mw']:.2f}, {s2['fcr50_sig_jump_ceil_mw']:.2f}) MW`, and every validated alternative estimator listed below keeps the continuous optimum centered near 50 MW and locks **`{d['call']}`**.

## Alternative Answers / Paths

### Valid routes

- **Predetermined-Wind 2SLS and Euler LIML (Step 1):** yield `beta_perm = {s1_v['v_2sls_wind']['beta_perm']:.4f}` (`c_opp = EUR {s1_v['v_2sls_wind']['c_opp']:.4f} k/MW-yr`, Q4 `p = {q4_s1['v_2sls_wind']['p_val']:.4f}`) and `beta_perm = {s1_v['v_liml']['beta_perm']:.4f}` (`c_opp = EUR {s1_v['v_liml']['c_opp']:.4f} k/MW-yr`, Q4 `p = {q4_s1['v_liml']['p_val']:.4f}`), both MID band and keeping `{d['call']}` unchanged.
- **Lagged-State Campbell-Shiller VAR Plug-In, 4-Lag Wind-Only HAC GMM, and Split-Half Average HAC GMM (Step 1):** yield `c_opp = EUR {s1_v['v_cs_var']['c_opp']:.4f} k/MW-yr` (Q4 `p = {q4_s1['v_cs_var']['p_val']:.4f}`), `EUR {s1_v['v_gmm_w3']['c_opp']:.4f} k/MW-yr` (Q4 `p = {q4_s1['v_gmm_w3']['p_val']:.4f}`), and `EUR {s1_v['v_split_gmm']['c_opp']:.4f} k/MW-yr`, all MID band and keeping `{d['call']}` unchanged.
- **Kitagawa HMM-SVJ `K = 17`, `K = 25`, and Sparse-Capped (`p <= 15%`) Zero-Mean HMM Merton-Scaled (Step 2, exact `RV - IV`):** yield `sigma_jump = {s2_v['v_hmm_k17']['sig_jump_mw']:.4f} MW` (Q4 `JB p = {q4_k17['jb_p']:.4f}`, `tail3 = {q4_k17['tail3_pct']:.3f}%`), `{s2_v['v_hmm_k25']['sig_jump_mw']:.4f} MW` (`JB p = {q4_k25['jb_p']:.4f}`, `{q4_k25['tail3_pct']:.3f}%`), and `{q4_mert['sig_jump_mw']:.4f} MW` (`JB p = {q4_mert['jb_p']:.4f}`, `{q4_mert['tail3_pct']:.3f}%`), all sparse (`<= 15%`), passing untruncated out-of-interval Q4 calibration, and keeping `{d['call']}` unchanged.
- **Out-of-Interval Leave-One-Out (`k(0) = 0`) Gaussian-Kernel SVJ-EM and Sparse Causal Log-GARCH(1,1)-Bimodal (Step 2, exact `RV - IV`):** uniform-probability LOO `bw = 12` (`{q4_lu12['sig_jump_mw']:.4f} MW`, Q4 `JB p = {q4_lu12['jb_p']:.4f}`, `tail3 = {q4_lu12['tail3_pct']:.3f}%`), `bw = 16` (`{s2_v['v_loo_unif16']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu16['jb_p']:.4f}`, `{q4_lu16['tail3_pct']:.3f}%`), `bw = 24` (`{s2_v['v_loo_unif24']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lu24['jb_p']:.4f}`, `{q4_lu24['tail3_pct']:.3f}%`), 8-octile `bw = 24` (`{s2_v['v_loo_oct24']['sig_jump_mw']:.4f} MW`, `JB p = {q4_lo24['jb_p']:.4f}`, `{q4_lo24['tail3_pct']:.3f}%`), and sparse-capped Hourly Log-GARCH(1,1)-Bimodal (`{q4_lgb['sig_jump_mw']:.4f} MW`, `p_jump = {q4_lgb['p_jump'] * 100.0:.2f}%`, Q4 `JB p = {q4_lgb['jb_p']:.4f}`, `{q4_lgb['tail3_pct']:.3f}%`) all satisfy `p_jump <= 15%`, pass untruncated Q4 calibration, and keep `{d['call']}` unchanged.
- **Exact Truncated-Normal Short-Side EM (Step 3):** yields `beta_DR = {s3_v['v_mn_em']['beta_dr']:.6f} kW/kWh`, `R_vpp = {s3_v['v_mn_em']['r_vpp_mw']:.4f} MW` (VPP_30MW), keeping `{d['call']}` unchanged.
- **Correlated Bivariate-Normal Short-Side MLE (Step 3):** yields `beta_DR = {s3_v['v_mn_bvn']['beta_dr']:.6f} kW/kWh`, `R_vpp = {s3_v['v_mn_bvn']['r_vpp_mw']:.4f} MW` (VPP_30MW), keeping `{d['call']}` unchanged.

### Tempting wrong approaches

1. **Adopting the shipped v2.4 legacy staging outputs directly (plain contemporaneous OLS + static 3.5*SD ACE alarm + pooled univariate OLS):** produces `c_opp = EUR {s1_w['legacy_ols']['c_opp']:.4f} k/MW-yr` (LOW), `sigma_jump = {s2_w['legacy_static_sd3']['sig_jump_mw']:.4f} MW`, and `R_vpp = {s3_w['legacy_uni_ols']['r_vpp_mw']:.4f} MW` (`beta_DR = {s3_w['legacy_uni_ols']['beta_dr']:.6f} kW/kWh`, VPP_10MW), selecting the wrong commitment **`{wrs['legacy_etl_v24']['call']}`** (continuous optimum {wrs['legacy_etl_v24']['r_cont_mw']:.2f} MW). A direct data check rules it out on all three feeds: contemporaneous OLS ignores forward-looking intertemporal pricing and fails Q4 orthogonality (`Wald = {q4_s1['wrong_ols_delta0']['wald']:.2f}`, `p = {q4_s1['wrong_ols_delta0']['p_val']:.4f}`), a static 3.5-SD alarm fails Schedule Section 2.2's Q4 Gaussian diffusion calibration (`kurt = {q4_sd3['kurt']:+.4f}`, `JB p = {q4_sd3['jb_p']:.4f}`), and pooled OLS conflates battery capability with {s3['feeder_bind_pct']:.2f}% feeder thermal curtailment.
2. **Self-confirming textbook econometric, multipower, hard-threshold, non-sparse GARCH-Merton, self-including kernel, and deterministic-kink replacements (`ARDL(3,3)` / `VAR(3)` cumulative IRF / `DL(12)` / naive forward OLS / 2-step `VAR(3)` plug-in conditioning on `P_t` + Bipower Variation / MedRV / MinRV / Tripower / local MAD or local-BV or calibrated Mancini LOO hard-thresholds / self-including narrow kernels / Raw GARCH(1,1)-Merton / global 2-GMM + quadratic `Poly2`, headroom slicing, upper-quantile regression, SFA, ordinary MoE, or deterministic-kink additive-error NLLS `Y = min(a + beta_DR*kWh + c*SOC, C0 + c_L*load + c_T*temp) + eps`):** produces `c_opp = EUR {s1_w['ardl_3_3']['c_opp']:.4f} k/MW-yr` under `ARDL(3,3)` and `EUR {s1_w['var3_cum_irf']['c_opp']:.4f} k/MW-yr` under `VAR(3)` cumulative IRF (both LOW: `ARDL(3,3)` flips the composite schedule to `{s1_w['ardl_3_3']['alone_call']}` while `VAR(3)` cumulative IRF crosses the `EUR {s1['fcr50_to_60_copp_floor']:.2f} k/MW-yr` threshold and flips the discrete block itself to `{s1_w['var3_cum_irf']['alone_call']}`; naive forward OLS lands LOW at `EUR {s1_w['naive_forward_ols']['c_opp']:.4f}` -> `{s1_w['naive_forward_ols']['alone_call']}`, and 2-step `VAR(3)` plug-in with `P_t` collapses to `EUR {s1_w['var3_plugin_with_pt']['c_opp']:.4f}` -> `{s1_w['var3_plugin_with_pt']['alone_call']}`), `sigma_jump = {q4_bv['sig_jump_mw']:.4f} MW` under Bipower Variation (`{q4_bv['alone_fcr_block']}` alone), `{q4_med['sig_jump_mw']:.4f} MW` under MedRV (`{q4_med['alone_fcr_block']}`), `{q4_min['sig_jump_mw']:.4f} MW` under MinRV (`{q4_min['alone_fcr_block']}`), `{q4_tpv['sig_jump_mw']:.4f} MW` under Tripower (`{q4_tpv['alone_fcr_block']}`), `{q4_mad25['sig_jump_mw']:.4f} MW` under 25-tick MAD `4.0-sigma` (`{q4_mad25['alone_fcr_block']}`), `{q4_lbv35['sig_jump_mw']:.4f} MW` under local-BV `3.5-sigma` (`{q4_lbv35['alone_fcr_block']}`), `{q4_manc['sig_jump_mw']:.4f} MW` under calibrated Mancini LOO-Gaussian `2.85-sigma` hard-thresholding (`{q4_manc['alone_fcr_block']}`), `{q4_gu['sig_jump_mw']:.4f} MW` under unconstrained Raw GARCH(1,1)-Merton (`{q4_gu['alone_fcr_block']}`, flagging `{s2_w['raw_garch_merton_uncon']['p_jump_pct']:.2f}% > 15%` of intervals as trips), and `{q4_gmm2['sig_jump_mw']:.4f} MW` under global 2-GMM (`{q4_gmm2['alone_fcr_block']}`), and `R_vpp = {s3_w['poly2_p05']['r_vpp_mw']:.4f} MW` under `Poly2 @ p05` (`VPP_20MW`; top-15% low-load slicing `{s3_w['top15_headroom_ols']['r_vpp_mw']:.2f} MW`, `Poly2 @ min` `{s3_w['poly2_min']['r_vpp_mw']:.2f} MW`, 95th-percentile quantile regression `{s3_w['quantreg_95']['r_vpp_mw']:.2f} MW`, standard SFA `{s3_w['std_sfa']['r_vpp_mw']:.2f} MW`, ordinary 2-component MoE `{s3_w['ord_2comp_moe']['r_vpp_mw']:.2f} MW`) or `beta_DR = {nk['beta_dr']:.6f} kW/kWh` and `R_vpp = {nk['r_vpp_mw']:.4f} MW` (`VPP_20MW`, curtailment share `{nk['feeder_bind_pct']:.2f}%`, `{nk['feeder_bind_count']:,}` of `4,800` activations) under deterministic-kink additive-error NLLS (flipping the VPP tier alone to **`{nk['alone_call']}`**), while the full rigorous standard-DE route selects **`{wrs['rigorous_standard_de']['call']}`** (continuous optimum {wrs['rigorous_standard_de']['r_cont_mw']:.2f} MW). A direct data check rules out every single one: (a) strong negative price-to-next-wind Granger anticipation (`t = {s1['granger_p_to_w_t']:.2f}`) proves forward-looking pricing and refutes backward-looking `ARDL`/`VAR` multipliers (which target transitory mean-reverting pass-through rather than a permanent 8,760-hour shift), while naive forward OLS (`Wald = {q4_s1['wrong_forward_ols']['wald']:.2f}`, `p = 0.0000`) and 2-step `VAR(3)` plug-in with `P_t` (`Wald = {q4_s1['wrong_var3_plugin_pt']['wald']:.2f}`, `p = 0.0000`) fail held-out Q4 Euler orthogonality due to regressor endogeneity; (b) Bipower Variation (`kurt = {q4_bv['kurt']:+.4f}`, `JB p = {q4_bv['jb_p']:.4f}`), MedRV (`kurt = {q4_med['kurt']:+.4f}`), MinRV (`kurt = {q4_min['kurt']:+.4f}`), Tripower (`kurt = {q4_tpv['kurt']:+.4f}`), 25-tick MAD `4.0-sigma` (`kurt = {q4_mad25['kurt']:+.4f}`), local-BV thresholds, sparse-capped Raw GARCH(1,1)-Merton (`kurt = {q4_g15['kurt']:+.4f}`, `JB p = {q4_g15['jb_p']:.4f}`), and global 2-GMM (`kurt = {q4_gmm2['kurt']:+.4f}`) all fail Schedule Section 2.2's held-out Q4 Gaussian diffusion calibration gate, calibrated Mancini LOO hard-thresholding fails the untruncated 3-sigma tail requirement (`P(|z| > 3.0) = {q4_manc['tail3_pct']:.3f}% < 0.15%` due to hard truncation at `c = 2.85`), self-including narrow kernels violate the out-of-interval standardization rule, and unconstrained Raw GARCH(1,1)-Merton violates the `<= 15%` discrete trip ceiling; and (c) Maddala-Nelson dominates `Poly2`, SFA, ordinary MoE, and deterministic-kink NLLS by `Delta BIC = +{s3['dbic_vs_poly2']:.2f}`, `+{s3['dbic_vs_sfa']:.2f}`, `+{s3['dbic_vs_moe']:.2f}`, and `+{nk['dbic_vs_mn']:.2f}` (`Vuong z = +{nk['vuong_z_bic_adj']:.2f}`), `Poly2` leaves negative residual skewness (`{s3['poly2_resid_skew']:.4f}`), and deterministic-kink NLLS suffers Jensen's inequality attenuation exposed on its own residuals by a `{nk['kink_mean_resid_kw']:.4f} kW` tight-kink bias (`t = {nk['kink_t_stat']:.2f}`, `n = {nk['kink_n']}`), kink negative skewness (`{nk['kink_skew']:.4f}`), Clark variance compression near the crossing (`Levene F = {nk['levene_f']:.2f}`), and a strictly nested Clark-expectation NLLS test (`F = {nk['clark_f_stat']:.2f}`, cutting SSE by `{nk['clark_delta_sse']:.2f} kW^2` and restoring `beta_DR = {nk['clark_beta_dr']:.6f} kW/kWh`, `R_vpp = {nk['clark_r_vpp_mw']:.4f} MW` `VPP_30MW`).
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
        print(f"Refreshed ag_task14 v9 submission.md only: {res['submission_md']}")
    else:
        print(f"Built ag_task14 v9 goldens and submission.md: golden.zip={Path(res['golden_zip']).stat().st_size:,} bytes")
