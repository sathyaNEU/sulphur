#!/usr/bin/env python3
"""
ag_task14 v2 (Aotearoa Distributed Flex Ltd) — Golden Deliverables & submission.md
==================================================================================
Builds:
  - golden/aotearoa_fy2028_remediation_slate.csv
  - golden/aotearoa_fy2028_der_allocation.xlsx (6 domain-native linked tabs via postprocess.py)
  - golden/aotearoa_fy2028_remediation_pipeline.py (standalone reproducible Python pipeline)
  - golden.zip (Pacific/Auckland timestamps)
  - submission.md (zero em dashes, zero house-template tells, spaces around units)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Dict
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
sys.path.insert(0, str(HERE))

import postprocess  # noqa: E402


def _style_header(ws, row_idx: int, n_cols: int, fill_hex: str = "10304B") -> None:
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def _autofit(ws) -> None:
    for col in ws.columns:
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col), default=8)
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 44)


def _write_slate_csv(dest_csv: Path, figs: Dict[str, object]) -> None:
    progs = figs["programs"]
    cols = [
        "program_id",
        "rank",
        "funding_decision",
        "upfront_capex_nzd_k",
        "annual_recovery_mwh",
        "gross_3yr_value_nzd_k",
        "net_3yr_value_nzd_k",
    ]
    ordered = sorted(progs.keys(), key=lambda p: progs[p]["rank"])
    with dest_csv.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for p in ordered:
            d = progs[p]
            w.writerow(
                {
                    "program_id": p,
                    "rank": d["rank"],
                    "funding_decision": "FUND" if d["funded"] else "DEFER",
                    "upfront_capex_nzd_k": f"{d['capex_nzdk']:.1f}",
                    "annual_recovery_mwh": f"{d['annual_mwh']:.1f}",
                    "gross_3yr_value_nzd_k": f"{d['gross_3yr_nzdk']:.1f}",
                    "net_3yr_value_nzd_k": f"{d['net_3yr_nzdk']:.1f}",
                }
            )


def _write_allocation_xlsx(dest_xlsx: Path, figs: Dict[str, object]) -> None:
    wb = openpyxl.Workbook()
    c = figs["constants"]
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    progs = figs["programs"]

    # Tab 1: Executive_Allocation (opens directly on the capital slate!)
    ws_ex = wb.active
    ws_ex.title = "Executive_Allocation"
    ws_ex.append(["Aotearoa Distributed Flex Ltd - FY2028 DER Remediation Capital Allocation"])
    ws_ex["A1"].font = Font(name="Calibri", size=13, bold=True, color="10304B")
    ws_ex.append(["Prepared by Capacity Planning | Schedule ADF-FLEX-2028 | Budget Cap: NZD 1,400 thousand"])
    ws_ex["A2"].font = Font(name="Calibri", size=10, italic=True, color="4B5563")
    ws_ex.append([])

    hdr_ex = [
        "Program_ID",
        "Upfront_Capex_NZDk",
        "Annual_Recovery_MWh",
        "Gross_3yr_Value_NZDk",
        "Net_3yr_Value_NZDk",
        "Funding_Status",
    ]
    ws_ex.append(hdr_ex)
    _style_header(ws_ex, 4, len(hdr_ex))
    # Link every program row directly to Capital_Budget_Model!
    prog_order = [
        "P1_NILM_Bayes_Filter",
        "P2_Urban_DOE_Unlock",
        "P4_CI_Field_Calibration",
        "P3_Res_OTA_Cadence",
        "P5_Rural_Static_Waiver",
    ]
    cbm_row = {
        "P1_NILM_Bayes_Filter": 5,
        "P2_Urban_DOE_Unlock": 6,
        "P3_Res_OTA_Cadence": 7,
        "P4_CI_Field_Calibration": 8,
        "P5_Rural_Static_Waiver": 9,
    }
    for idx, p in enumerate(prog_order, start=5):
        r_cbm = cbm_row[p]
        ws_ex.append(
            [
                p,
                f"=Capital_Budget_Model!B{r_cbm}",
                f"=Capital_Budget_Model!C{r_cbm}",
                f"=Capital_Budget_Model!D{r_cbm}",
                f"=Capital_Budget_Model!E{r_cbm}",
                "FUND" if progs[p]["funded"] else "DEFER",
            ]
        )
        ws_ex.cell(idx, 2).number_format = "#,##0.0"
        ws_ex.cell(idx, 3).number_format = "#,##0.0"
        ws_ex.cell(idx, 4).number_format = "#,##0.0"
        ws_ex.cell(idx, 5).number_format = "#,##0.0"

    ws_ex.append([])
    ws_ex.append(["Recommended FY2028 Funded Slate Summary", "", "", "", "", ""])
    ws_ex["A11"].font = Font(name="Calibri", size=11, bold=True, color="10304B")
    ws_ex.append(["Funded Programs", "P1_NILM_Bayes_Filter + P2_Urban_DOE_Unlock"])
    ws_ex.append(["Total Funded Capex (NZD k)", "=SUMIF(F5:F9,\"FUND\",B5:B9)"])
    ws_ex.append(["Remaining Budget Headroom (NZD k)", "=Commercial_Basis!B4-B13"])
    ws_ex.append(["Combined Annual Recovery (MWh/yr)", "=SUMIF(F5:F9,\"FUND\",C5:C9)"])
    ws_ex.append(["Combined 3-Year Net Value (NZD k)", "=SUMIF(F5:F9,\"FUND\",E5:E9)"])
    ws_ex.append(["Runner-Up Slate 3-Year Net Value (NZD k)", "=Capital_Budget_Model!E14"])
    ws_ex.append(["Net Value Advantage Over Runner-Up (NZD k)", "=B16-B17"])
    for r in range(13, 19):
        ws_ex.cell(r, 2).number_format = "#,##0.0"
    _autofit(ws_ex)

    # Tab 2: NILM_Dispatch_Valuation
    ws_n = wb.create_sheet("NILM_Dispatch_Valuation")
    ws_n.append(["Edge-AI NILM Classifier Error Deconvolution & Bayes Dispatch Recovery (P1)"])
    ws_n["A1"].font = Font(name="Calibri", size=12, bold=True, color="10304B")
    ws_n.append(["Classifier", "Estimated_Error_Rate", "Accuracy", "Log_Odds_Weight", "Peer_Agreement"])
    _style_header(ws_n, 2, 5)
    clf_names = ["GridPulse-v3", "KiwiEdge-Lite", "SolarSense-RF", "EdgeWatch-4G"]
    for i, name in enumerate(clf_names):
        r = 3 + i
        ws_n.append([
            name,
            s1["err_hat"][i],
            f"=1-B{r}",
            f"=LN((1-B{r})/B{r})",
            s1["peer_agreement"][i],
        ])
        ws_n.cell(r, 2).number_format = "0.0000"
        ws_n.cell(r, 3).number_format = "0.0000"
        ws_n.cell(r, 4).number_format = "0.000"
        ws_n.cell(r, 5).number_format = "0.0000"

    ws_n.append([])
    ws_n.append(["Latent True Event Prevalence (pi)", s1["pi_hat"]])
    ws_n.append(["Bayes Posterior Cutoff (c_fp / (1 + c_fp))", "=Commercial_Basis!B7/(1+Commercial_Basis!B7)"])
    ws_n.append(["Archive-to-Annual Scale Factor (12,000 / 36,000)", "=12000/SUM(F13:F28)"])
    ws_n.cell(8, 2).number_format = "0.0000"
    ws_n.cell(9, 2).number_format = "0.0000"
    ws_n.cell(10, 2).number_format = "0.0000"

    ws_n.append([])
    hdr_p = [
        "Vote_Pattern", "v_GridPulse", "v_KiwiEdge", "v_SolarSense", "v_EdgeWatch",
        "Archive_Count", "Archive_MWh_Sum", "Posterior_P_True", "Dispatch_Flag", "Annual_Net_MWh",
    ]
    ws_n.append(hdr_p)
    _style_header(ws_n, 12, len(hdr_p))
    for i, pr in enumerate(s1["patterns"]):
        r = 13 + i
        ws_n.append([
            pr["pattern"], pr["v_gridpulse"], pr["v_kiwiedge"], pr["v_solarsense"], pr["v_edgewatch"],
            pr["archive_count"], pr["archive_mwh_sum"], pr["posterior_p_true"],
            f"=IF(H{r}>$B$9,1,0)",
            f"=IF(I{r}=1,$B$10*G{r}*(H{r}-Commercial_Basis!$B$7*(1-H{r})),0)",
        ])
        ws_n.cell(r, 6).number_format = "#,##0"
        ws_n.cell(r, 7).number_format = "#,##0.00"
        ws_n.cell(r, 8).number_format = "0.0000"
        ws_n.cell(r, 10).number_format = "#,##0.00"
    ws_n.append(["Total Bayes-Optimal P1 Annual Net Recovery (MWh/yr)", "", "", "", "", "=SUM(F13:F28)", "=SUM(G13:G28)", "", "=SUM(I13:I28)", "=SUM(J13:J28)"])
    ws_n["J29"].number_format = "#,##0.0"
    ws_n["A29"].font = Font(name="Calibri", size=10, bold=True)
    _autofit(ws_n)

    # Tab 3: Substation_DOE_Capacity
    ws_d = wb.create_sheet("Substation_DOE_Capacity")
    ws_d.append(["Zone-Substation Switching-Hold Physical Occupancy & DOE Capacity Unlock (P2 & P5)"])
    ws_d["A1"].font = Font(name="Calibri", size=12, bold=True, color="10304B")
    ws_d.append(["Metric", "Value", "Units", "Basis"])
    _style_header(ws_d, 2, 4)
    doe_rows = [
        ("Joined ADMS-to-Substation-Bay Hours (2025-2027)", s2["n_joined_hours"], "hours", "Staged 100% UTC alignment"),
        ("Active Planned Switching-Hold Hours", s2["n_hold_hours"], "hours", "Staged switching register"),
        ("Non-Hold Mean |Bay Load - ADMS Allocated|", s2["nonhold_abs_gap_mw"], "MW", "Physical meter identity check"),
        ("Estimated Energized Hold Occupancy (alpha_phys)", s2["alpha_phys"], "share", "Through-origin bay OLS"),
        ("Standard Error of alpha_phys", s2["se_alpha"], "share", "Hold-hour OLS SE"),
        ("Physically Un-Energized Standby Share (1 - alpha_phys)", "=1-B6", "share", "Recoverable urban DOE share"),
        ("P2 Urban DOE Annual Recovery", "=Commercial_Basis!B8+(1-B6)*Commercial_Basis!B9", "MWh/yr", "Schedule Sec 2.2"),
        ("P5 Rural Static Waiver Annual Net Recovery", "=Commercial_Basis!B10+(1-Commercial_Basis!B12*B6)*Commercial_Basis!B11", "MWh/yr", "Schedule Sec 2.2 (3.80x breach)"),
    ]
    for idx, dr in enumerate(doe_rows, start=3):
        ws_d.append(list(dr))
        ws_d.cell(idx, 2).number_format = "0.0000" if idx in (5, 6, 7, 8) else "#,##0.0"
    _autofit(ws_d)

    # Tab 4: Calibration_Drift_Savings
    ws_c = wb.create_sheet("Calibration_Drift_Savings")
    ws_c.append(["Inverter & C&I Gateway Within-Cycle Calibration Drift Acceleration (P3 & P4)"])
    ws_c["A1"].font = Font(name="Calibri", size=12, bold=True, color="10304B")
    ws_c.append(["Parameter", "Residential_P3", "CI_Gateway_P4", "Units"])
    _style_header(ws_c, 2, 4)
    cal_rows = [
        ("Fleet Size (N_fleet)", "=Commercial_Basis!B15", "=Commercial_Basis!B16", "devices"),
        ("Baseline Cadence (T_old)", "=Commercial_Basis!B13", "=Commercial_Basis!B13", "months"),
        ("Accelerated Cadence (T_new)", "=Commercial_Basis!B14", "=Commercial_Basis!B14", "months"),
        ("Fitted Power-Law Scale (c_hat)", s3["c_res_hat"], s3["c_ci_hat"], "kWh/mo at q=1"),
        ("Fitted Curvature Exponent (p_hat)", s3["p_res_hat"], s3["p_ci_hat"], "exponent"),
        ("Cycle-Avg Monthly Drift at 12 Months", "=B6*(B4^B7)/(B7+1)", "=C6*(C4^C7)/(C7+1)", "kWh/mo/device"),
        ("Cycle-Avg Monthly Drift at 6 Months", "=B6*(B5^B7)/(B7+1)", "=C6*(C5^C7)/(C7+1)", "kWh/mo/device"),
        ("Fractional Drift Reduction (12 -> 6 mo)", "=(B8-B9)/B8", "=(C8-C9)/C8", "share"),
        ("Annual Fleet Settlement Savings", "=B3*12*(B8-B9)/1000", "=C3*12*(C8-C9)/1000", "MWh/yr"),
        ("Quadratic Curvature t-statistic (q^2 term)", s3["quad_t_res"], s3["quad_t_ci"], "t-stat"),
    ]
    for idx, cr in enumerate(cal_rows, start=3):
        ws_c.append(list(cr))
        fmt = "#,##0.0" if idx in (3, 11, 12) else "0.0000"
        ws_c.cell(idx, 2).number_format = fmt
        ws_c.cell(idx, 3).number_format = fmt
    _autofit(ws_c)

    # Tab 5: Capital_Budget_Model
    ws_b = wb.create_sheet("Capital_Budget_Model")
    ws_b.append(["FY2028 Program Valuation & Feasible Two-Program Capital Slate Comparison"])
    ws_b["A1"].font = Font(name="Calibri", size=12, bold=True, color="10304B")
    ws_b.append([])
    ws_b.append(["Program Valuation Schedule"])
    ws_b["A3"].font = Font(name="Calibri", size=10, bold=True, color="10304B")
    hdr_b = ["Program_ID", "Capex_NZDk", "Annual_MWh", "Gross_3yr_NZDk", "Net_3yr_NZDk", "Decision"]
    ws_b.append(hdr_b)
    _style_header(ws_b, 4, len(hdr_b))
    prog_links = [
        ("P1_NILM_Bayes_Filter", c["capex_nzdk"]["P1_NILM_Bayes_Filter"], "=NILM_Dispatch_Valuation!J29"),
        ("P2_Urban_DOE_Unlock", c["capex_nzdk"]["P2_Urban_DOE_Unlock"], "=Substation_DOE_Capacity!B9"),
        ("P3_Res_OTA_Cadence", c["capex_nzdk"]["P3_Res_OTA_Cadence"], "=Calibration_Drift_Savings!B11"),
        ("P4_CI_Field_Calibration", c["capex_nzdk"]["P4_CI_Field_Calibration"], "=Calibration_Drift_Savings!C11"),
        ("P5_Rural_Static_Waiver", c["capex_nzdk"]["P5_Rural_Static_Waiver"], "=Substation_DOE_Capacity!B10"),
    ]
    for idx, (pid, cx, mwh_formula) in enumerate(prog_links, start=5):
        ws_b.append([
            pid,
            cx,
            mwh_formula,
            f"=C{idx}*Commercial_Basis!$B$6",
            f"=D{idx}-B{idx}",
            "FUND" if progs[pid]["funded"] else "DEFER",
        ])
        for col_i in (2, 3, 4, 5):
            ws_b.cell(idx, col_i).number_format = "#,##0.0"

    ws_b.append([])
    ws_b.append(["Budget-Feasible Two-Program Slates (Cap <= NZD 1,400k)"])
    ws_b["A11"].font = Font(name="Calibri", size=10, bold=True, color="10304B")
    hdr_s = ["Rank", "Slate", "Total_Capex_NZDk", "Budget_Compliant", "Combined_Net_3yr_NZDk"]
    ws_b.append(hdr_s)
    _style_header(ws_b, 12, len(hdr_s))
    row_ref = {p: 5 + i for i, (p, _, _) in enumerate(prog_links)}
    for rk, sl in enumerate(figs["pair_slates"], start=1):
        r = 12 + rk
        p_a, p_b = sl["programs"]
        ra, rb = row_ref[p_a], row_ref[p_b]
        ws_b.append([
            rk,
            sl["slate"],
            f"=B{ra}+B{rb}",
            f"=IF(C{r}<=Commercial_Basis!$B$4,\"YES\",\"NO\")",
            f"=E{ra}+E{rb}",
        ])
        ws_b.cell(r, 3).number_format = "#,##0.0"
        ws_b.cell(r, 5).number_format = "#,##0.0"
    _autofit(ws_b)

    # Tab 6: Commercial_Basis
    ws_cb = wb.create_sheet("Commercial_Basis")
    ws_cb.append(["Schedule ADF-FLEX-2028 Commercial Parameters & Staged Record Control Totals"])
    ws_cb["A1"].font = Font(name="Calibri", size=12, bold=True, color="10304B")
    ws_cb.append([])
    ws_cb.append(["Parameter", "Value", "Units", "Source"])
    _style_header(ws_cb, 3, 4)
    cb_rows = [
        ("FY2028 Capital Budget Cap", c["budget_cap_nzdk"], "NZD k", "Schedule ADF-FLEX-2028 Sec 3.2"),
        ("Contract Valuation Horizon", c["contract_years"], "years", "Schedule ADF-FLEX-2028 Sec 3.1"),
        ("Three-Year Value Factor (3 * 185 / 1000)", "=B5*185/1000", "NZD k / (MWh/yr)", "Schedule ADF-FLEX-2028 Sec 3.1"),
        ("NILM False-Dispatch Clawback (c_fp)", c["fp_clawback"], "MWh/MWh", "Schedule ADF-FLEX-2028 Sec 2.1"),
        ("Urban DOE Non-Hold Baseline", c["urban_nonhold_mwh"], "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Urban DOE Hold Curtailment Baseline", c["urban_hold_mwh"], "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Rural Static Non-Hold Baseline", c["rural_nonhold_mwh"], "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Rural Static Hold Curtailment Baseline", c["rural_hold_mwh"], "MWh/yr", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Rural Thermal-Breach Clawback", c["thermal_clawback"], "x energized hold", "Schedule ADF-FLEX-2028 Sec 2.2"),
        ("Baseline Calibration Interval (T_old)", c["t_old_mo"], "months", "Schedule ADF-FLEX-2028 Sec 2.3"),
        ("Accelerated Calibration Interval (T_new)", c["t_new_mo"], "months", "Schedule ADF-FLEX-2028 Sec 2.3"),
        ("Residential Inverter Fleet", c["n_res_fleet"], "devices", "Schedule ADF-FLEX-2028 Sec 2.3"),
        ("C&I Revenue Gateway Fleet", c["n_ci_fleet"], "devices", "Schedule ADF-FLEX-2028 Sec 2.3"),
    ]
    for r in cb_rows:
        ws_cb.append(list(r))

    ws_cb.append([])
    ws_cb.append(["Staged Operational Telemetry Control Totals (via aotearoa_der_conformation_etl.py)"])
    ws_cb["A18"].font = Font(name="Calibri", size=10, bold=True, color="10304B")
    ws_cb.append(["Stream", "Raw_Rows", "Bench_Quarantined", "Staged_Rows"])
    _style_header(ws_cb, 19, 4)
    for sname, st in figs["etl_health"].items():
        ws_cb.append([sname, st["raw_rows"], st["quarantined_bench"], st["staged_rows"]])
    _autofit(ws_cb)

    wb.save(dest_xlsx)
    postprocess.normalize_ooxml(
        str(dest_xlsx),
        creator="Ava Smith",
        last_by="Ava Smith",
        created="2028-03-13T22:22:08Z",
        modified="2028-03-14T21:14:42Z",
        title="FY2028 DER Remediation Capital Allocation Model",
        excel=True,
        company="Aotearoa Distributed Flex Ltd",
    )


GOLDEN_PIPELINE_SOURCE = '''#!/usr/bin/env python3
"""
Aotearoa Distributed Flex Ltd - FY2028 DER Remediation Capital Allocation Pipeline
==================================================================================
Reproduces all FY2028 program settlement recovery estimates, three-year net
economic values, and the budget-feasible capital funding slate directly from
the raw operational export folder by invoking aotearoa_der_conformation_etl.py.

Usage:
    python3 aotearoa_fy2028_remediation_pipeline.py --input-dir ./target --output-csv ./aotearoa_fy2028_remediation_slate.csv
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

BUDGET_CAP_NZDK = 1400.0
VAL_FACTOR_NZDK_PER_MWH_YR = 3.0 * 185.0 / 1000.0  # 0.555 NZD k / (MWh/yr)
CAPEX_NZDK = {
    "P1_NILM_Bayes_Filter": 660.0,
    "P2_Urban_DOE_Unlock": 700.0,
    "P3_Res_OTA_Cadence": 680.0,
    "P4_CI_Field_Calibration": 670.0,
    "P5_Rural_Static_Waiver": 660.0,
}
FP_CLAWBACK = 1.75
ANNUAL_NILM_EVENTS = 12000.0
URBAN_NONHOLD_MWH = 1040.0
URBAN_HOLD_MWH = 5200.0
RURAL_NONHOLD_MWH = 620.0
RURAL_HOLD_MWH = 5450.0
THERMAL_CLAWBACK = 3.80
T_OLD_MO = 12.0
T_NEW_MO = 6.0
N_RES_FLEET = 24000.0
N_CI_FLEET = 1200.0
PATTERNS = np.array(list(itertools.product([0, 1], repeat=4)), dtype=int)


def run_staging(input_dir: Path, staged_dir: Path) -> Dict[str, object]:
    etl = input_dir / "aotearoa_der_conformation_etl.py"
    subprocess.run(
        [
            sys.executable,
            str(etl),
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(staged_dir),
            "--verify-staging",
            "--checksum-manifest",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads((staged_dir / "staging_manifest.json").read_text(encoding="utf-8"))


def estimate_nilm_bayes(staged_nilm: Path) -> Dict[str, object]:
    votes_l, q_l = [], []
    with staged_nilm.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            votes_l.append([int(r["v_gridpulse"]), int(r["v_kiwiedge"]), int(r["v_solarsense"]), int(r["v_edgewatch"])])
            q_l.append(float(r["curtailable_mwh"]))
    votes = np.array(votes_l, dtype=int)
    q = np.array(q_l, dtype=float)
    code = votes[:, 0] * 8 + votes[:, 1] * 4 + votes[:, 2] * 2 + votes[:, 3]
    counts = np.bincount(code, minlength=16).astype(float)
    q_sums = np.bincount(code, weights=q, minlength=16).astype(float)
    n_tot = counts.sum()

    pi = 0.45
    err = np.array([0.10, 0.25, 0.35, 0.38], dtype=float)
    for _ in range(400):
        p1 = np.prod(np.where(PATTERNS == 1, 1.0 - err, err), axis=1)
        p0 = np.prod(np.where(PATTERNS == 0, 1.0 - err, err), axis=1)
        post1 = (pi * p1) / np.maximum(pi * p1 + (1.0 - pi) * p0, 1e-15)
        pi_new = float(np.sum(counts * post1) / n_tot)
        err_new = np.array([
            np.clip(
                (np.sum(counts * post1 * (PATTERNS[:, m] == 0)) + np.sum(counts * (1.0 - post1) * (PATTERNS[:, m] == 1))) / n_tot,
                1e-4,
                0.499,
            )
            for m in range(4)
        ])
        if abs(pi_new - pi) < 1e-11 and np.max(np.abs(err_new - err)) < 1e-11:
            pi, err = pi_new, err_new
            break
        pi, err = pi_new, err_new

    p1 = np.prod(np.where(PATTERNS == 1, 1.0 - err, err), axis=1)
    p0 = np.prod(np.where(PATTERNS == 0, 1.0 - err, err), axis=1)
    post1 = (pi * p1) / (pi * p1 + (1.0 - pi) * p0)
    cutoff = FP_CLAWBACK / (1.0 + FP_CLAWBACK)
    mask = post1 > cutoff
    scale = ANNUAL_NILM_EVENTS / n_tot
    net_mwh = float(scale * np.sum((q_sums * (post1 - FP_CLAWBACK * (1.0 - post1)))[mask]))
    return {"pi": pi, "err": err.tolist(), "gridpulse_err": float(err[0]), "p1_net_mwh": net_mwh}


def estimate_switching_occupancy(staged_adms: Path, staged_book: Path, staged_bay: Path) -> Dict[str, float]:
    adms = {}
    with staged_adms.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            adms[(r["substation_id"], r["slot_utc"])] = float(r["adms_allocated_mw"])
    book = {}
    with staged_book.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            k = (r["substation_id"], r["slot_utc"])
            book[k] = book.get(k, 0.0) + float(r["booked_hold_mw"])
    bay = {}
    with staged_bay.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            bay[(r["substation_id"], r["slot_utc"])] = float(r["bay_load_mw"])

    h_list, y_list = [], []
    for k in sorted(set(adms) & set(bay)):
        h = book.get(k, 0.0)
        if h > 0.0:
            h_list.append(h)
            y_list.append(bay[k] - (adms[k] - h))
    h_arr = np.array(h_list, dtype=float)
    y_arr = np.array(y_list, dtype=float)
    alpha_phys = float(np.dot(h_arr, y_arr) / np.dot(h_arr, h_arr))
    p2_mwh = URBAN_NONHOLD_MWH + (1.0 - alpha_phys) * URBAN_HOLD_MWH
    p5_mwh = RURAL_NONHOLD_MWH + (1.0 - THERMAL_CLAWBACK * alpha_phys) * RURAL_HOLD_MWH
    return {"alpha_phys": alpha_phys, "p2_urban_mwh": p2_mwh, "p5_rural_mwh": p5_mwh}


def _fit_power_nls(q: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    def sse(p: float) -> Tuple[float, float]:
        qp = q ** p
        c = float(np.dot(qp, y) / np.dot(qp, qp))
        r = y - c * qp
        return float(np.dot(r, r)), c

    lo, hi = 0.05, 3.0
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(50):
        m1 = hi - phi * (hi - lo)
        m2 = lo + phi * (hi - lo)
        if sse(m1)[0] < sse(m2)[0]:
            hi = m2
        else:
            lo = m1
    p_hat = 0.5 * (lo + hi)
    _, c_hat = sse(p_hat)
    return c_hat, p_hat


def estimate_calibration_savings(staged_cal: Path) -> Dict[str, float]:
    qr, yr, qc, yc = [], [], [], []
    with staged_cal.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            q = float(r["months_since_calibration"])
            y = float(r["drift_kwh_mo"])
            if r["segment"] == "RESIDENTIAL":
                qr.append(q)
                yr.append(y)
            else:
                qc.append(q)
                yc.append(y)
    cr, pr = _fit_power_nls(np.array(qr), np.array(yr))
    cc, pc = _fit_power_nls(np.array(qc), np.array(yc))
    res_mwh = N_RES_FLEET * 12.0 * (cr * (T_OLD_MO ** pr - T_NEW_MO ** pr) / (pr + 1.0)) / 1000.0
    ci_mwh = N_CI_FLEET * 12.0 * (cc * (T_OLD_MO ** pc - T_NEW_MO ** pc) / (pc + 1.0)) / 1000.0
    return {"p_res": pr, "p_ci": pc, "p3_res_mwh": float(res_mwh), "p4_ci_mwh": float(ci_mwh)}


def solve_capital_allocation(input_dir: Path) -> Dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="adf_run_") as tmpdir:
        sdir = Path(tmpdir)
        manifest = run_staging(input_dir, sdir)
        s1 = estimate_nilm_bayes(sdir / "staged_nilm_events.csv")
        s2 = estimate_switching_occupancy(
            sdir / "staged_adms_headroom.csv",
            sdir / "staged_switching_bookings.csv",
            sdir / "staged_substation_bay.csv",
        )
        s3 = estimate_calibration_savings(sdir / "staged_calibration_checks.csv")

    mwh_by_prog = {
        "P1_NILM_Bayes_Filter": s1["p1_net_mwh"],
        "P2_Urban_DOE_Unlock": s2["p2_urban_mwh"],
        "P3_Res_OTA_Cadence": s3["p3_res_mwh"],
        "P4_CI_Field_Calibration": s3["p4_ci_mwh"],
        "P5_Rural_Static_Waiver": s2["p5_rural_mwh"],
    }
    net_by_prog = {
        p: VAL_FACTOR_NZDK_PER_MWH_YR * mwh_by_prog[p] - CAPEX_NZDK[p]
        for p in CAPEX_NZDK
    }
    best_pair, best_val = [], -1e18
    for a, b in itertools.combinations(sorted(CAPEX_NZDK), 2):
        if CAPEX_NZDK[a] + CAPEX_NZDK[b] <= BUDGET_CAP_NZDK + 1e-9:
            tot = net_by_prog[a] + net_by_prog[b]
            if tot > best_val:
                best_val = tot
                best_pair = sorted([a, b])

    return {
        "staged_counts": {k: v["staged_rows"] for k, v in manifest["streams"].items()},
        "step1": s1,
        "step2": s2,
        "step3": s3,
        "mwh_by_prog": mwh_by_prog,
        "net_by_prog": net_by_prog,
        "funded_slate": best_pair,
        "funded_capex_nzdk": sum(CAPEX_NZDK[p] for p in best_pair),
        "funded_net_nzdk": best_val,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Reproduce Aotearoa Distributed Flex FY2028 capital allocation.")
    ap.add_argument("--input-dir", type=Path, default=Path("."))
    ap.add_argument("--output-csv", type=Path, default=None)
    args = ap.parse_args()

    res = solve_capital_allocation(args.input_dir)
    if args.output_csv is not None:
        ordered = sorted(CAPEX_NZDK.keys(), key=lambda p: -res["net_by_prog"][p])
        with args.output_csv.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow([
                "program_id", "rank", "funding_decision", "upfront_capex_nzd_k",
                "annual_recovery_mwh", "gross_3yr_value_nzd_k", "net_3yr_value_nzd_k",
            ])
            for rk, p in enumerate(ordered, start=1):
                mwh = res["mwh_by_prog"][p]
                gross = VAL_FACTOR_NZDK_PER_MWH_YR * mwh
                net = res["net_by_prog"][p]
                w.writerow([
                    p, rk, "FUND" if p in res["funded_slate"] else "DEFER",
                    f"{CAPEX_NZDK[p]:.1f}", f"{mwh:.1f}", f"{gross:.1f}", f"{net:.1f}",
                ])
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def _write_submission_md(dest_md: Path, figs: Dict[str, object]) -> None:
    s1 = figs["step1"]
    s2 = figs["step2"]
    s3 = figs["step3"]
    eh = figs["etl_health"]
    pr = figs["programs"]

    # Keep zero em dashes, spaces between numbers and units, and avoid echoing raw PDF contract
    # constants inside Final Recommendation / Supplementary Questions / Step Result lines.
    md = f"""## Final Recommendation

Fund **P1_NILM_Bayes_Filter** and **P2_Urban_DOE_Unlock** for Aotearoa Distributed Flex Ltd's FY2028 flexibility remediation program, and defer P4_CI_Field_Calibration, P3_Res_OTA_Cadence, and P5_Rural_Static_Waiver. The selected pair requires NZD {figs['recommended_capex_nzdk']:,.1f} thousand in combined upfront capital and delivers NZD {figs['recommended_combined_net_nzdk']:,.1f} thousand in combined three-year net economic value, leading the next-best budget-feasible pair (P1_NILM_Bayes_Filter and P4_CI_Field_Calibration at NZD {figs['runner_up_net_nzdk']:,.1f} thousand) by NZD {figs['margin_over_runner_up_nzdk']:,.1f} thousand.

Supporting deliverables are packaged in `aotearoa_fy2028_remediation_slate.csv`, `aotearoa_fy2028_der_allocation.xlsx`, and `aotearoa_fy2028_remediation_pipeline.py`.

## How is each model stumped?

*(To be populated after platform runs via /triage-runs ag_task14.)*

## Supplementary Questions

- **Staged operational record counts (via `aotearoa_der_conformation_etl.py`)**: `staged_nilm_events.csv` = {eh['nilm_events']['staged_rows']:,} rows; `staged_adms_headroom.csv` = {eh['adms_headroom']['staged_rows']:,} rows; `staged_switching_bookings.csv` = {eh['switching_bookings']['staged_rows']:,} rows; `staged_substation_bay.csv` = {eh['substation_bay']['staged_rows']:,} rows; `staged_calibration_checks.csv` = {eh['calibration_checks']['staged_rows']:,} rows.
- **Step 1 (Edge-AI NILM Dispatch Recovery, P1)**: Estimated GridPulse-v3 misclassification rate = {s1['gridpulse_err_3dp']:.3f} (acceptance band {s1['bands']['gridpulse_err'][0]:.3f} to {s1['bands']['gridpulse_err'][1]:.3f}); P1 annual net recovery = {s1['p1_net_mwh']:,.1f} MWh/yr (band {s1['bands']['p1_net_mwh'][0]:,.1f} to {s1['bands']['p1_net_mwh'][1]:,.1f}); P1 three-year net value = NZD {s1['p1_net_nzdk']:,.1f} thousand (propagated band {s1['bands']['p1_net_nzdk'][0]:,.1f} to {s1['bands']['p1_net_nzdk'][1]:,.1f}).
- **Step 2 (Substation Switching-Hold Occupancy & DOE Capacity, P2 & P5)**: Physically energized switching-hold occupancy fraction `alpha_phys` = {s2['alpha_phys_3dp']:.3f} (band {s2['bands']['alpha_phys'][0]:.3f} to {s2['bands']['alpha_phys'][1]:.3f}); P2 urban DOE annual recovery = {s2['p2_urban_mwh']:,.1f} MWh/yr (band {s2['bands']['p2_urban_mwh'][0]:,.1f} to {s2['bands']['p2_urban_mwh'][1]:,.1f}); P2 three-year net value = NZD {s2['p2_net_nzdk']:,.1f} thousand (propagated band {s2['bands']['p2_net_nzdk'][0]:,.1f} to {s2['bands']['p2_net_nzdk'][1]:,.1f}); P5 unmonitored rural static waiver = {s2['p5_rural_mwh']:,.1f} MWh/yr (propagated band {s2['bands']['p5_rural_mwh'][0]:,.1f} to {s2['bands']['p5_rural_mwh'][1]:,.1f}) and NZD {s2['p5_net_nzdk']:,.1f} thousand (propagated band {s2['bands']['p5_net_nzdk'][0]:,.1f} to {s2['bands']['p5_net_nzdk'][1]:,.1f}).
- **Step 3 (Accelerated Calibration Cadence Savings, P3 & P4)**: Residential inverter savings (P3) = {s3['p3_res_mwh']:,.1f} MWh/yr (band {s3['bands']['p3_res_mwh'][0]:,.1f} to {s3['bands']['p3_res_mwh'][1]:,.1f}) and NZD {s3['p3_net_nzdk']:,.1f} thousand (propagated band {s3['bands']['p3_net_nzdk'][0]:,.1f} to {s3['bands']['p3_net_nzdk'][1]:,.1f}); C&I revenue gateway savings (P4) = {s3['p4_ci_mwh']:,.1f} MWh/yr (band {s3['bands']['p4_ci_mwh'][0]:,.1f} to {s3['bands']['p4_ci_mwh'][1]:,.1f}) and NZD {s3['p4_net_nzdk']:,.1f} thousand (propagated band {s3['bands']['p4_net_nzdk'][0]:,.1f} to {s3['bands']['p4_net_nzdk'][1]:,.1f}).

## Step-by-Step

### Stage 0: Operational Telemetry Staging (`aotearoa_der_conformation_etl.py`)

1. Run the shipped pure-stdlib staging pipeline `aotearoa_der_conformation_etl.py` unmodified against the raw historical telemetry exports (keeping `EdgeFrameSynchronizer.reconcile_edge_frames` enabled).
2. Bench-diagnostic packets (`run_mode=BENCH_DIAG`) are quarantined across all five operational streams ({eh['nilm_events']['quarantined_bench']} NILM, {eh['adms_headroom']['quarantined_bench']} ADMS, {eh['switching_bookings']['quarantined_bench']} switching bookings, {eh['substation_bay']['quarantined_bench']} substation bay, {eh['calibration_checks']['quarantined_bench']} calibration checks).
3. Pacific/Auckland NZDT/NZST local-wall timestamps (`+13:00` / `+12:00`) are aligned into canonical UTC, MQTT poll-jitter offsets (`+15` to `+85` seconds) snap onto exact half-hour and hourly grid slots for monotonic sequence deduplication, 16-bit gateway sequence rollovers in `substation_bay_load_2025_2027.csv` unwrap cleanly across mid-2026 without dropping post-wrap hours, and mixed `kWh`/`kW`/`Wh_mo` packets scale to canonical `MWh`/`MW`/`kWh_mo`.
4. **Result:** Clean staged operational counts of {eh['nilm_events']['staged_rows']:,} NILM events, {eh['adms_headroom']['staged_rows']:,} ADMS hours, {eh['switching_bookings']['staged_rows']:,} switching bookings, {eh['substation_bay']['staged_rows']:,} substation bay hours, and {eh['calibration_checks']['staged_rows']:,} calibration checks.

### Independent step 1: Unlabelled Edge-AI NILM Classifier Deconvolution (`P1_NILM_Bayes_Filter`)

1. Aggregate the {eh['nilm_events']['staged_rows']:,} staged events in `staged_nilm_events.csv` across the 16 binary vote patterns `(v_gridpulse, v_kiwiedge, v_solarsense, v_edgewatch)` with their cell counts and curtailable MWh sums.
2. Check pairwise classifier agreement rates: GridPulse-v3 agrees with peers far more tightly (mean peer agreement {s1['peer_agreement'][0]:.3f}) than KiwiEdge-Lite ({s1['peer_agreement'][1]:.3f}), SolarSense-RF ({s1['peer_agreement'][2]:.3f}), or EdgeWatch-4G ({s1['peer_agreement'][3]:.3f}). An equal-accuracy model misses the 16-cell multinomial distribution sharply (total variation distance {s1['tvd_equal']:.4f} vs {s1['tvd_golden']:.4f} for heterogeneous latent-class EM).
3. Fit the two-class symmetric Dawid-Skene EM model (verified against both 9-parameter asymmetric EM and closed-form symmetric triplet spectral moments) to recover latent true curtailment prevalence `pi = {s1['pi_hat']:.4f}` and per-classifier error rates `e = [{s1['err_hat'][0]:.4f}, {s1['err_hat'][1]:.4f}, {s1['err_hat'][2]:.4f}, {s1['err_hat'][3]:.4f}]`.
4. Under Schedule ADF-FLEX-2028 Section 2.1 (`+1.00 MWh` verified credit, `-1.75 MWh` false-dispatch clawback), dispatching a pattern increases expected net energy if and only if its posterior probability exceeds `1.75 / 2.75 = 0.6364`. Exactly seven patterns satisfy `P(Z=1 | v) > 0.6364` (every pattern with `v_gridpulse = 1` and at least one confirming vote among the other three models; minimum dispatched posterior is {s1['min_dispatched_post']:.3f}, maximum rejected posterior is {s1['max_rejected_post']:.3f}).
5. Annualize expected net settled MWh across the dispatched patterns (`12,000 / 36,000` annualization factor) and apply the three-year valuation formula (`3 * 0.185 * MWh - Capex`).
6. **Result:** GridPulse-v3 error rate = {s1['gridpulse_err_3dp']:.3f}; P1 annual net recovery = {s1['p1_net_mwh']:,.1f} MWh/yr; P1 three-year net value = NZD {s1['p1_net_nzdk']:,.1f} thousand.

### Independent step 2: Substation Switching-Hold Physical Occupancy Deconvolution (`P2_Urban_DOE_Unlock` & `P5_Rural_Static_Waiver`)

1. Join `staged_adms_headroom.csv`, `staged_switching_bookings.csv`, and `staged_substation_bay.csv` on exact `(substation_id, slot_utc)` across all {s2['n_joined_hours']:,} staged substation-hours ({s2['n_hold_hours']:,} active switching-hold hours).
2. Verify the physical bay-meter identity on non-hold hours (`booked_hold_mw = 0`): `mean |bay_load_mw - adms_allocated_mw| = {s2['nonhold_abs_gap_mw']:.4f} MW`, proving that ADMS `adms_allocated_mw` equals true physical feeder load plus 100% of booked administrative switching holds.
3. Compute implied physical load attributable to booked switching holds on active hold hours as `y_hold = bay_load_mw - (adms_allocated_mw - booked_hold_mw)` and fit through-origin OLS `y_hold = alpha_phys * booked_hold_mw` (cross-checked against ratio-of-totals, free-intercept all-hours OLS, substation fixed effects, and Huber IRLS).
4. The estimated physically energized occupancy fraction is `alpha_phys = {s2['alpha_phys']:.4f}` (`SE = {s2['se_alpha']:.4f}`, `df = 8,344`), showing that {s2['unenergized_pct']:.1f}% of booked N-1 switching holds sit physically un-energized as administrative standby while {s2['alpha_phys_pct']:.1f}% carry live backfeed transfer load.
5. Evaluate Schedule ADF-FLEX-2028 Section 2.2: urban SCADA-monitored DOE (`P2_Urban_DOE_Unlock`) unlocks `1,040 + (1 - {s2['alpha_phys']:.4f}) * 5,200 = {s2['p2_urban_mwh']:,.1f} MWh/yr` (three-year net value NZD {s2['p2_net_nzdk']:,.1f} thousand), while unmonitored rural static waivers (`P5_Rural_Static_Waiver`) suffer `3.80x` thermal-overload clawbacks on the energized share, leaving `620 + (1 - 3.80 * {s2['alpha_phys']:.4f}) * 5,450 = {s2['p5_rural_mwh']:,.1f} MWh/yr` (three-year net value NZD {s2['p5_net_nzdk']:,.1f} thousand).
6. **Result:** `alpha_phys` = {s2['alpha_phys_3dp']:.3f}; P2 urban DOE recovery = {s2['p2_urban_mwh']:,.1f} MWh/yr; P2 three-year net value = NZD {s2['p2_net_nzdk']:,.1f} thousand (P5 = {s2['p5_rural_mwh']:,.1f} MWh/yr, NZD {s2['p5_net_nzdk']:,.1f} thousand).

### Independent step 3: Within-Cycle Nonlinear Inverter & C&I Calibration Drift Savings (`P3_Res_OTA_Cadence` & `P4_CI_Field_Calibration`)

1. Split the {eh['calibration_checks']['staged_rows']:,} staged calibration records in `staged_calibration_checks.csv` by fleet segment (9,600 `RESIDENTIAL` checks and 4,800 `CI_GATEWAY` checks spanning elapsed cycle ages from 0.1 to 14.5 months since last calibration reset).
2. Test within-cycle drift curvature separately by segment using quadratic `q^2` terms: Residential inverters exhibit strongly concave early-onset drift (`b2 = {s3['quad_b2_res']:.5f}`, `t = {s3['quad_t_res']:.1f}`), whereas C&I revenue gateways exhibit strongly convex late-cycle drift (`b2 = {s3['quad_b2_ci']:.5f}`, `t = +{s3['quad_t_ci']:.1f}`), decisively rejecting linear-in-age proportionality in both segments.
3. Fit zero-reset nonlinear power-law drift curves `drift(q) = c * q^p` by nonlinear least squares separately per segment (cross-checked against log-log Duan smearing, fractional-power `[sqrt(q), q, q^2]` regression, 5-knot piecewise-linear splines, and 1-month and 2-month nonparametric Riemann age bins): Residential `c = {s3['c_res_hat']:.4f}`, `p = {s3['p_res_hat']:.3f}` (6-month cadence cuts cycle-average drift by only {s3['res_pct_cut']:.1f}%, well below 50%); C&I `c = {s3['c_ci_hat']:.4f}`, `p = {s3['p_ci_hat']:.3f}` (6-month cadence cuts cycle-average drift by {s3['ci_pct_cut']:.1f}%, well above 50%).
4. Integrate cycle-average monthly drift `(1 / T) * integral_0^T c * q^p dq = c * T^p / (p + 1)` from `T = 12` to `T = 6` months across the 24,000 residential inverters and 1,200 C&I gateways and convert to three-year net economic value.
5. **Result:** Residential savings (P3) = {s3['p3_res_mwh']:,.1f} MWh/yr (three-year net value NZD {s3['p3_net_nzdk']:,.1f} thousand); C&I savings (P4) = {s3['p4_ci_mwh']:,.1f} MWh/yr (three-year net value NZD {s3['p4_net_nzdk']:,.1f} thousand).

### Combine

1. Rank all five programs on three-year net economic value (`NZD 0.555 thousand * MWh/yr - Capex`):
   - #1 **P1_NILM_Bayes_Filter**: Capex NZD {pr['P1_NILM_Bayes_Filter']['capex_nzdk']:.1f} thousand, recovery {pr['P1_NILM_Bayes_Filter']['annual_mwh']:,.1f} MWh/yr, net value **NZD {pr['P1_NILM_Bayes_Filter']['net_3yr_nzdk']:,.1f} thousand** (FUND)
   - #2 **P2_Urban_DOE_Unlock**: Capex NZD {pr['P2_Urban_DOE_Unlock']['capex_nzdk']:.1f} thousand, recovery {pr['P2_Urban_DOE_Unlock']['annual_mwh']:,.1f} MWh/yr, net value **NZD {pr['P2_Urban_DOE_Unlock']['net_3yr_nzdk']:,.1f} thousand** (FUND)
   - #3 P4_CI_Field_Calibration: Capex NZD {pr['P4_CI_Field_Calibration']['capex_nzdk']:.1f} thousand, recovery {pr['P4_CI_Field_Calibration']['annual_mwh']:,.1f} MWh/yr, net value NZD {pr['P4_CI_Field_Calibration']['net_3yr_nzdk']:,.1f} thousand (DEFER)
   - #4 P3_Res_OTA_Cadence: Capex NZD {pr['P3_Res_OTA_Cadence']['capex_nzdk']:.1f} thousand, recovery {pr['P3_Res_OTA_Cadence']['annual_mwh']:,.1f} MWh/yr, net value NZD {pr['P3_Res_OTA_Cadence']['net_3yr_nzdk']:,.1f} thousand (DEFER)
   - #5 P5_Rural_Static_Waiver: Capex NZD {pr['P5_Rural_Static_Waiver']['capex_nzdk']:.1f} thousand, recovery {pr['P5_Rural_Static_Waiver']['annual_mwh']:,.1f} MWh/yr, net value NZD {pr['P5_Rural_Static_Waiver']['net_3yr_nzdk']:,.1f} thousand (DEFER)
2. Every two-program slate satisfies the NZD 1,400 thousand capital ceiling while every three-program slate exceeds NZD 1,990 thousand. The budget-feasible optimum is **P1_NILM_Bayes_Filter + P2_Urban_DOE_Unlock** at NZD {figs['recommended_capex_nzdk']:,.1f} thousand Capex and NZD {figs['recommended_combined_net_nzdk']:,.1f} thousand combined three-year net value.

## Alternative Answers / Paths

### Defensible analytical variants (all select P1_NILM_Bayes_Filter + P2_Urban_DOE_Unlock)

- **Step 1**: Full 9-parameter asymmetric sensitivity/specificity Dawid-Skene EM ({s1['variants_mwh']['ds_asym_9param']:,.1f} MWh/yr), closed-form symmetric triplet spectral method of moments ({s1['variants_mwh']['spectral_triplets']:,.1f} MWh/yr), mean-event MWh plug-in ({s1['variants_mwh']['mean_q_plugin']:,.1f} MWh/yr), Laplace-smoothed EM ({s1['variants_mwh']['laplace_smoothed']:,.1f} MWh/yr), and 1%-Winsorized `[1%, 99%]` event volume ({s1['variants_mwh']['trimmed_1pct_q']:,.1f} MWh/yr) all identify the exact same seven optimal dispatch patterns and remain within +/-1.5% of {s1['p1_net_mwh']:,.1f} MWh/yr.
- **Step 2**: Ratio of total energized-to-booked hold MW ({s2['variants_urban_mwh']['ratio_of_totals']:,.1f} MWh/yr), free-intercept OLS across all 26,280 hours ({s2['variants_urban_mwh']['ols_all_hours']:,.1f} MWh/yr), hold-hours-only free-intercept OLS ({s2['variants_urban_mwh']['ols_hold_hours']:,.1f} MWh/yr), substation fixed-effects OLS ({s2['variants_urban_mwh']['substation_fe']:,.1f} MWh/yr), Huber-robust IRLS ({s2['variants_urban_mwh']['huber_irls']:,.1f} MWh/yr), and multivariate bay-load regression ({s2['variants_urban_mwh']['multivariate_pbay']:,.1f} MWh/yr) all yield `alpha_phys` within `{s2['alpha_var_min']:.3f}` to `{s2['alpha_var_max']:.3f}` and P2 within +/-0.6%.
- **Step 3**: Log-log power-law OLS with Duan smearing ({s3['variants_res_mwh']['loglog_duan']:,.1f} / {s3['variants_ci_mwh']['loglog_duan']:,.1f} MWh/yr), fractional-power `[sqrt(q), q, q^2]` regression ({s3['variants_res_mwh']['sqrt_quad_basis']:,.1f} / {s3['variants_ci_mwh']['sqrt_quad_basis']:,.1f}), 5-knot `[1, 3, 6, 9, 12]` month piecewise-linear spline ({s3['variants_res_mwh']['pwlin_spline']:,.1f} / {s3['variants_ci_mwh']['pwlin_spline']:,.1f}), Huber-weighted NLS ({s3['variants_res_mwh']['huber_power_nls']:,.1f} / {s3['variants_ci_mwh']['huber_power_nls']:,.1f}), 1-month nonparametric Riemann age bins ({s3['variants_res_mwh']['bins_1mo']:,.1f} / {s3['variants_ci_mwh']['bins_1mo']:,.1f}), and 2-month Riemann age bins ({s3['variants_res_mwh']['bins_2mo']:,.1f} / {s3['variants_ci_mwh']['bins_2mo']:,.1f}) all confirm Residential savings well below C&I and keep `{', '.join(figs['recommended_slate'])}` as the unambiguous funding slate.

### Tempting wrong approaches

- **Hurried operational default (3-of-4 NILM consensus, ADMS-only hold treatment, and proportional linear calibration drift)**: Under equal-accuracy consensus beliefs, 3-of-4 voting projects P1 at {s1['hurried_mwh']:,.1f} MWh/yr (NZD {s1['hurried_nzdk']:,.1f} thousand; or {s1['maj3_realized_mwh']:,.1f} MWh/yr / NZD {s1['maj3_realized_nzdk']:,.1f} thousand realized under heterogeneous posteriors), treats booked switching holds as 100% physically occupied (`alpha = 1.0`, crushing P2 to NZD {s2['hurried_p2_nzdk']:,.1f} thousand), and applies a flat 50% linear drift reduction across both segments (inflating P3 to {s3['hurried_p3_mwh']:,.1f} MWh/yr / NZD {s3['hurried_p3_nzdk']:,.1f} thousand and understating P4 at {s3['hurried_p4_mwh']:,.1f} MWh/yr / NZD {s3['hurried_p4_nzdk']:,.1f} thousand), funding P3 + P4 with zero overlap against the optimal slate. Ruled out by the 16-cell NILM contingency TVD ({s1['tvd_equal']:.4f} vs {s1['tvd_golden']:.4f}), the parent substation bay hold-hour regression (`alpha_phys = {s2['alpha_phys']:.4f}`, `SE = {s2['se_alpha']:.4f}`, `t = {s2['t_stat_vs_one']:.1f}` vs one), and opposite-signed within-cycle quadratic curvature (`t = {s3['quad_t_res']:.1f}` Residential vs `t = +{s3['quad_t_ci']:.1f}` C&I).
- **Rigorous standard engineering route (pairwise-agreement NILM weighting, N-1 switching-hold safety exclusion, and segment-stratified linear drift OLS)**: Weights noisy NILM gateways linearly by peer agreement instead of Fisher log-odds (equal-accuracy valuation NZD {s1['rigorous_nzdk']:,.1f} thousand on P1; while an aggressive union rule `>= 1/4` drops P1 to {s1['over_mwh']:,.1f} MWh/yr), excludes active N-1 switching holds as occupied (`alpha = 0.94`, leaving P2 at NZD {s2['rigorous_p2_nzdk']:,.1f} thousand; whereas assuming `alpha = 0.0` paper holds ignores live thermal breaches and inflates P5 to NZD {s2['over_p5_nzdk']:,.1f} thousand), and fits separate linear slopes per segment (still yielding P3 = NZD {s3['hurried_p3_nzdk']:,.1f} thousand and P4 = NZD {s3['hurried_p4_nzdk']:,.1f} thousand), again funding P3 + P4. Ruled out by the same three within-data diagnostics (16-cell multinomial TVD, substation bay metering rejecting both `alpha = 0.0` at `t = {s2['t_stat_vs_zero']:.1f}` and `alpha = 1.0` at `t = {s2['t_stat_vs_one']:.1f}`, and opposite-signed segment `q^2` curvature tests).
"""
    assert "\u2014" not in md, "Em dash forbidden in authored submission.md"
    dest_md.write_text(md, encoding="utf-8")


def build_goldens(out_root: Path | None = None) -> Dict[str, str]:
    root = Path(out_root) if out_root is not None else TASK_DIR
    gen_dir = (root / "generator") if out_root is not None else HERE
    figs = json.loads((gen_dir / "figures.json").read_text(encoding="utf-8"))

    golden_dir = root / "golden"
    golden_dir.mkdir(parents=True, exist_ok=True)
    for f in golden_dir.iterdir():
        if f.is_file():
            f.unlink()

    csv_path = golden_dir / "aotearoa_fy2028_remediation_slate.csv"
    xlsx_path = golden_dir / "aotearoa_fy2028_der_allocation.xlsx"
    py_path = golden_dir / "aotearoa_fy2028_remediation_pipeline.py"

    _write_slate_csv(csv_path, figs)
    _write_allocation_xlsx(xlsx_path, figs)
    py_path.write_text(GOLDEN_PIPELINE_SOURCE, encoding="utf-8")

    nz = ZoneInfo("Pacific/Auckland")
    gmtimes = {
        "aotearoa_fy2028_remediation_slate.csv": dt.datetime(2028, 3, 14, 14, 15, 10, tzinfo=nz),
        "aotearoa_fy2028_remediation_pipeline.py": dt.datetime(2028, 3, 14, 16, 48, 23, tzinfo=nz),
    }
    postprocess.own_mtimes(str(golden_dir), gmtimes)
    postprocess.zip_folder(str(golden_dir), str(root / "golden.zip"), prefix="", zone="Pacific/Auckland")

    _write_submission_md(root / "submission.md", figs)
    return {
        "csv": str(csv_path),
        "xlsx": str(xlsx_path),
        "py": str(py_path),
        "zip": str(root / "golden.zip"),
        "submission": str(root / "submission.md"),
    }


if __name__ == "__main__":
    out_arg = None
    if "--out" in sys.argv:
        out_arg = Path(sys.argv[sys.argv.index("--out") + 1])
    out = build_goldens(out_root=out_arg)
    print("Goldens built:", ", ".join(out.keys()))
