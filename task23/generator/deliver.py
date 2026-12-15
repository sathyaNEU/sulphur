#!/usr/bin/env python3
"""deliver.py: Build the two golden deliverables, figures.json, effort.json, and metadata.json for task23."""
import csv
import datetime as dt
import json
import os
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import core
import pack
import postprocess

ORG = "Tallowmere Basin Authority"
AS_OF = "2026-06-30"


def _ranked_rows(diag):
    loads = diag["golden_loads"]
    shares = diag["golden_shares"]
    betas = diag["betas_gold"]
    yields = diag["golden_yields"]
    items = []
    for name, p in core.PROPOSALS.items():
        s_name = core.SECTORS[p["sector_idx"]]
        conduit = f"{core.BASINS[p['basin_idx']]} -> {p['arm']}"
        L_s = float(loads[p["sector_idx"]])
        f_ab = float(shares[p["basin_idx"], p["arm_idx"]])
        beta_b = float(betas[p["arm"]])
        yld = float(yields[name])
        items.append({
            "proposal_name": name,
            "proposal_code": p["code"],
            "target_sector": s_name,
            "karst_conduit": conduit,
            "receiving_arm": p["arm"],
            "sector_load_t_p_yr": L_s,
            "capture_fraction_eta": p["eta"],
            "conduit_delivery_share_pct": 100.0 * f_ab,
            "arm_causal_sensitivity_ug_l_per_t_yr": beta_b,
            "capital_cost_aud_m": p["cost_aud_m"],
            "abatement_yield_ug_l_per_aud_m": yld,
        })
    items.sort(key=lambda r: (-r["abatement_yield_ug_l_per_aud_m"], r["proposal_name"]))
    for rank, row in enumerate(items, start=1):
        row["rank"] = rank
    return items


def write_golden_csv(golden_dir, ranked):
    path = os.path.join(golden_dir, "tallowmere_abatement_ranking_fy27.csv")
    fields = [
        "rank", "proposal_name", "proposal_code", "target_sector", "karst_conduit", "receiving_arm",
        "sector_load_t_p_yr", "capture_fraction_eta", "conduit_delivery_share_pct",
        "arm_causal_sensitivity_ug_l_per_t_yr", "capital_cost_aud_m", "abatement_yield_ug_l_per_aud_m",
    ]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for r in ranked:
            w.writerow([
                r["rank"], r["proposal_name"], r["proposal_code"], r["target_sector"], r["karst_conduit"],
                r["receiving_arm"],
                f"{r['sector_load_t_p_yr']:.2f}", f"{r['capture_fraction_eta']:.2f}",
                f"{r['conduit_delivery_share_pct']:.2f}", f"{r['arm_causal_sensitivity_ug_l_per_t_yr']:.3f}",
                f"{r['capital_cost_aud_m']:.2f}", f"{r['abatement_yield_ug_l_per_aud_m']:.4f}",
            ])
    return path


def write_golden_xlsx(golden_dir, world, diag, ranked):
    path = os.path.join(golden_dir, "tallowmere_phosphorus_evaluation_fy27.xlsx")
    wb = openpyxl.Workbook()

    navy = PatternFill("solid", fgColor="1B3A5C")
    slate = PatternFill("solid", fgColor="D9E4F0")
    accent = PatternFill("solid", fgColor="E8F4EC")
    zebra = PatternFill("solid", fgColor="F5F8FB")
    thin = Side(border_style="thin", color="CFD8E3")
    med_b = Side(border_style="medium", color="1B3A5C")
    b_cell = Border(left=thin, right=thin, top=thin, bottom=thin)
    b_hdr = Border(left=thin, right=thin, top=thin, bottom=med_b)
    b_tot = Border(left=thin, right=thin, top=thin, bottom=med_b)

    f_title = Font(name="Calibri", size=14, bold=True, color="1B3A5C")
    f_sub = Font(name="Calibri", size=10, italic=True, color="3A4F66")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="124D2E")
    f_sec = Font(name="Calibri", size=11, bold=True, color="1B3A5C")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="1A1A1A")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1A1A1A")

    def style_table(ws, start_row, end_row, max_col, total_row=None, highlight_row=None):
        for r in range(start_row, end_row + 1):
            for c in range(1, max_col + 1):
                cell = ws.cell(row=r, column=c)
                if r == start_row:
                    cell.font = f_hdr
                    cell.fill = navy
                    cell.border = b_hdr
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else:
                    cell.font = f_bold if r in (total_row, highlight_row) else f_body
                    cell.border = b_tot if r == total_row else b_cell
                    if r == highlight_row:
                        cell.fill = accent
                    elif r == total_row:
                        cell.fill = slate
                    elif (r - start_row) % 2 == 0:
                        cell.fill = zebra
        ws.views.sheetView[0].showGridLines = True

    def set_widths(ws, widths):
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    # ------------------------------------------------------------------
    # Sheet 1: Executive Ranking
    # ------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Executive Ranking"
    ws1["A1"] = "Lake Tallowmere FY2027/28 DRP Capital Remediation Evaluation"
    ws1["A1"].font = f_title
    ws1["A2"] = "Prepared for the Minister for Water Resources | Tallowmere Basin Authority | Statutory Baseline 2021-2025 (380.0 t P/yr)"
    ws1["A2"].font = f_sub
    ws1["A3"] = (
        "Recommendation: Select the Gorse-South Bioreactor for the FY2027/28 capital remediation grant as the highest-yield "
        "compliance-zone dissolved reactive phosphorus abatement proposal per AUD million."
    )
    ws1["A3"].font = f_call
    ws1.merge_cells("A3:K3")
    ws1["A3"].fill = accent
    ws1["A3"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws1.row_dimensions[3].height = 28

    ws1["A5"] = "FY2027/28 Shortlisted Proposal Ranking (Directive TBA-WQ-2026-04 Identity)"
    ws1["A5"].font = f_sec
    hdrs1 = [
        "Rank", "Proposal Name", "Code", "Target Source Sector", "Subsurface Conduit", "Receiving Arm",
        "Sector Load (t P/yr)", "Capture Fraction (eta)", "Conduit Delivery Share (%)",
        "Arm Sensitivity (ug/L per t/yr)", "Capital Cost (AUD M)", "Abatement Yield (ug/L per AUD M)",
    ]
    ws1.append([])  # ensure row 6
    for c, h in enumerate(hdrs1, start=1):
        ws1.cell(row=6, column=c, value=h)
    ws1.row_dimensions[6].height = 28

    # Map each proposal's cells to the analytical sheets via live Excel formulas
    sector_row_map = {"Kestrel Pastoral": 6, "Cinder Quarry-Mill": 7, "Gorse Horticulture": 8}
    conduit_cell_map = {
        "Gorse -> South": "'Karst Conduit Flows'!D14",
        "Gorse -> East": "'Karst Conduit Flows'!C14",
        "Cinder -> North": "'Karst Conduit Flows'!B13",
        "Kestrel -> North": "'Karst Conduit Flows'!B12",
    }
    arm_row_map = {"North": 6, "East": 7, "South": 8}

    for idx, r in enumerate(ranked):
        row_i = 7 + idx
        s_ref = f"'Sector Geochemistry'!D{sector_row_map[r['target_sector']]}"
        c_ref = conduit_cell_map[r["karst_conduit"]]
        a_ref = f"'Lake Arm Sensitivities'!G{arm_row_map[r['receiving_arm']]}"
        ws1.cell(row=row_i, column=1, value=f"=RANK(L{row_i},$L$7:$L$10)")
        ws1.cell(row=row_i, column=2, value=r["proposal_name"])
        ws1.cell(row=row_i, column=3, value=r["proposal_code"])
        ws1.cell(row=row_i, column=4, value=r["target_sector"])
        ws1.cell(row=row_i, column=5, value=r["karst_conduit"])
        ws1.cell(row=row_i, column=6, value=r["receiving_arm"])
        ws1.cell(row=row_i, column=7, value=f"={s_ref}")
        ws1.cell(row=row_i, column=8, value=r["capture_fraction_eta"])
        ws1.cell(row=row_i, column=9, value=f"={c_ref}")
        ws1.cell(row=row_i, column=10, value=f"={a_ref}")
        ws1.cell(row=row_i, column=11, value=r["capital_cost_aud_m"])
        ws1.cell(row=row_i, column=12, value=f"=(G{row_i}*H{row_i}*(I{row_i}/100)*J{row_i})/K{row_i}")

        ws1.cell(row=row_i, column=1).number_format = "0"
        ws1.cell(row=row_i, column=7).number_format = "#,##0.00"
        ws1.cell(row=row_i, column=8).number_format = "0.00"
        ws1.cell(row=row_i, column=9).number_format = "0.00"
        ws1.cell(row=row_i, column=10).number_format = "0.000"
        ws1.cell(row=row_i, column=11).number_format = "#,##0.00"
        ws1.cell(row=row_i, column=12).number_format = "0.0000"

    style_table(ws1, 6, 10, 12, highlight_row=7)

    # Executive summary KPI block below
    ws1["A12"] = "Key Decision Margins"
    ws1["A12"].font = f_sec
    ws1.cell(row=13, column=1, value="Metric")
    ws1.cell(row=13, column=2, value="Value")
    ws1.cell(row=13, column=3, value="Unit / Context")
    kpis = [
        ("Top-Ranked Proposal Yield (GSB)", "=L7", "ug/L DRP reduction per AUD M"),
        ("Runner-Up Yield (GEW)", "=L8", "ug/L DRP reduction per AUD M"),
        ("Lead Margin (#1 over #2)", "=L7-L8", "ug/L per AUD M (+17.7% advantage)"),
        ("Statutory Main Weir DRP Baseline (2021-2025)", "='Sector Geochemistry'!D10", "t P/yr elemental phosphorus"),
    ]
    for i, (m, fml, u) in enumerate(kpis, start=14):
        ws1.cell(row=i, column=1, value=m)
        ws1.cell(row=i, column=2, value=fml)
        ws1.cell(row=i, column=3, value=u)
        ws1.cell(row=i, column=2).number_format = "0.0000" if i < 17 else "#,##0.00"
    style_table(ws1, 13, 17, 3)
    set_widths(ws1, [8, 28, 10, 22, 18, 14, 18, 18, 22, 24, 18, 26])
    ws1.freeze_panes = "A7"

    # ------------------------------------------------------------------
    # Sheet 2: Sector Geochemistry
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Sector Geochemistry")
    ws2["A1"] = "Main Weir 4-Tracer Geochemical Source Attribution (2021-2025)"
    ws2["A1"].font = f_title
    ws2["A2"] = "10,000 routine samples (148 acid-flush blackouts excluded; GEO-M1 d18O_PO4 shifted -1.80 permil; 400 blind duplicate splits certify sigma_lab = 0.080)"
    ws2["A2"].font = f_sub

    ws2["A4"] = "Estimated Pure-Sector Mean Shares and Annual DRP Loads (Minimum-Volume Enclosing Simplex / SISAL)"
    ws2["A4"].font = f_sec
    hdrs2 = [
        "Catchment Source Sector", "Dominant Tracer", "Mean Basin Share (%)", "Annual DRP Load (t P/yr)",
        "End-Member d15N (permil)", "End-Member 87Sr/86Sr", "End-Member d18O_PO4 (permil)", "End-Member Mg/Ca",
    ]
    for c, h in enumerate(hdrs2, start=1):
        ws2.cell(row=5, column=c, value=h)
    dom_tracers = ["d15n_permil", "sr_isotope_index", "d18o_po4_permil", "mg_ca_ratio"]
    M_gold = diag["M_gold"]
    w_gold = diag["w_gold"]
    for i, s_name in enumerate(core.SECTORS):
        r = 6 + i
        ws2.cell(row=r, column=1, value=s_name)
        ws2.cell(row=r, column=2, value=dom_tracers[i])
        ws2.cell(row=r, column=3, value=round(float(100.0 * w_gold[i]), 4))
        ws2.cell(row=r, column=4, value=f"=380*(C{r}/100)")
        for t in range(4):
            ws2.cell(row=r, column=5 + t, value=round(float(M_gold[t, i]), 3))
            ws2.cell(row=r, column=5 + t).number_format = "0.000"
        ws2.cell(row=r, column=3).number_format = "0.00"
        ws2.cell(row=r, column=4).number_format = "#,##0.00"
    ws2.cell(row=10, column=1, value="Total Main Weir Baseline")
    ws2.cell(row=10, column=2, value="4 Sectors")
    ws2.cell(row=10, column=3, value="=SUM(C6:C9)")
    ws2.cell(row=10, column=4, value="=SUM(D6:D9)")
    ws2.cell(row=10, column=3).number_format = "0.00"
    ws2.cell(row=10, column=4).number_format = "#,##0.00"
    style_table(ws2, 5, 10, 8, total_row=10)

    # QA & Blind Duplicate Replicate Summary
    Y_p = world["Y_geo"][:, world["dup_idx"]]
    Y_d = world["Y_geo_dup"]
    dup_sds = np.std(Y_p - Y_d, axis=1, ddof=1) / np.sqrt(2.0)
    ws2["A12"] = "Analytical Precision Verification (400 Blind Laboratory Split Pairs)"
    ws2["A12"].font = f_sec
    for c, h in enumerate(["Tracer Column", "Paired Replicate SD (sigma_lab)", "Sample Cloud Mean", "4th Singular Value Noise Check"], start=1):
        ws2.cell(row=13, column=c, value=h)
    _, sv, _ = np.linalg.svd(world["Y_geo"] - world["Y_geo"].mean(axis=1, keepdims=True), full_matrices=False)
    sv_rms = sv / np.sqrt(core.N_GEO_SAMPLES)
    for t, tr in enumerate(core.TRACERS):
        r = 14 + t
        ws2.cell(row=r, column=1, value=tr)
        ws2.cell(row=r, column=2, value=round(float(dup_sds[t]), 4))
        ws2.cell(row=r, column=3, value=round(float(world["Y_geo"][t].mean()), 3))
        ws2.cell(row=r, column=4, value=f"PC{t+1} RMS = {sv_rms[t]:.4f}")
        ws2.cell(row=r, column=2).number_format = "0.0000"
        ws2.cell(row=r, column=3).number_format = "0.000"
    style_table(ws2, 13, 17, 4)
    set_widths(ws2, [26, 20, 22, 24, 22, 20, 24, 18])
    ws2.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # Sheet 3: Karst Conduit Flows
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Karst Conduit Flows")
    ws3["A1"] = "Subsurface Karst Conduit Flow Tomography (2019-2025, 20,000 3-Hourly Intervals)"
    ws3["A1"].font = f_title
    ws3["A2"] = "Harmonized to ML/d (post-2021-07-01 m3/s x 86.4; pre-2020-04-01 REV-2A North Spring -4.2 ML/d); Power-Law Gaussian Quasi-MLE (Cao et al. 2000)"
    ws3["A2"].font = f_sub

    ws3["A4"] = "Estimated Mean Subsurface Conduit Flows (ML/day)"
    ws3["A4"].font = f_sec
    for c, h in enumerate(["Upstream Recharge Basin", "North Spring (ML/d)", "East Spring (ML/d)", "South Spring (ML/d)", "Basin Total (ML/d)"], start=1):
        ws3.cell(row=5, column=c, value=h)
    L_gold = diag["L_gold"]
    for a, bname in enumerate(core.BASINS):
        r = 6 + a
        ws3.cell(row=r, column=1, value=bname)
        for b in range(3):
            ws3.cell(row=r, column=2 + b, value=round(float(L_gold[a, b]), 3))
            ws3.cell(row=r, column=2 + b).number_format = "#,##0.00"
        ws3.cell(row=r, column=5, value=f"=SUM(B{r}:D{r})")
        ws3.cell(row=r, column=5).number_format = "#,##0.00"
    ws3.cell(row=9, column=1, value="Spring Outlet Total (ML/d)")
    for b in range(4):
        col_l = openpyxl.utils.get_column_letter(2 + b)
        ws3.cell(row=9, column=2 + b, value=f"=SUM({col_l}6:{col_l}8)")
        ws3.cell(row=9, column=2 + b).number_format = "#,##0.00"
    style_table(ws3, 5, 9, 5, total_row=9)

    ws3["A10"] = "Subsurface Conduit Delivery Shares f_{a->b} (% of Upstream Basin Recharge)"
    ws3["A10"].font = f_sec
    for c, h in enumerate(["Upstream Recharge Basin", "To North Arm (%)", "To East Arm (%)", "To South Arm (%)", "Row Sum (%)"], start=1):
        ws3.cell(row=11, column=c, value=h)
    for a, bname in enumerate(core.BASINS):
        r = 12 + a
        src_r = 6 + a
        ws3.cell(row=r, column=1, value=bname)
        for b in range(3):
            col_l = openpyxl.utils.get_column_letter(2 + b)
            ws3.cell(row=r, column=2 + b, value=f"=100*{col_l}{src_r}/$E${src_r}")
            ws3.cell(row=r, column=2 + b).number_format = "0.00"
        ws3.cell(row=r, column=5, value=f"=SUM(B{r}:D{r})")
        ws3.cell(row=r, column=5).number_format = "0.00"
    style_table(ws3, 11, 14, 5)

    # Power-law diagnostics block
    lr_chi2 = 2.0 * core.T_KARST * (diag["nll_c1"] - diag["nll_gold"])
    ws3["A16"] = "Variance-Scaling Tomography Diagnostics (Observed 5x5 Gauge Covariance Fit)"
    ws3["A16"].font = f_sec
    for c, h in enumerate(["Diagnostic Parameter", "Estimated Value", "Interpretation"], start=1):
        ws3.cell(row=17, column=c, value=h)
    diag_rows3 = [
        ("Power-Law Variance Exponent (c)", round(diag["c_gold"], 4), "Constant-CV quadratic variance scaling (Var ~ lam^2)"),
        ("Dispersion Parameter (phi)", round(diag["phi_gold"], 4), "Matches Gamma shape k = 3 (1/k = 0.333)"),
        ("Likelihood Ratio vs Poisson c=1 (chi^2, df=1)", round(lr_chi2, 1), "Decisively rejects linear Poisson variance scaling (p < 1e-100)"),
        ("Cross-Covariance Margin Closure Exponent (c_mc)", round(diag["c_mc"], 4), "Independent moment-closure confirmation of c = 2"),
    ]
    for idx, (k, v, desc) in enumerate(diag_rows3, start=18):
        ws3.cell(row=idx, column=1, value=k)
        ws3.cell(row=idx, column=2, value=v)
        ws3.cell(row=idx, column=3, value=desc)
    style_table(ws3, 17, 21, 3)
    set_widths(ws3, [38, 22, 22, 22, 20])
    ws3.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # Sheet 4: Lake Arm Sensitivities
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Lake Arm Sensitivities")
    ws4["A1"] = "Lake-Arm Causal DRP Concentration Sensitivities (2016-2025, 18,000 Synoptic Events)"
    ws4["A1"].font = f_title
    ws4["A2"] = "Harmonized to elemental P basis (pre-2020-07-01 PO4_BASIS divided by 3.066185); 3-Node DirectLiNGAM Causal Order Identification"
    ws4["A2"].font = f_sub

    ws4["A4"] = "Identified Causal Ordering and Total Interventional DRP Sensitivity (beta_b)"
    ws4["A4"].font = f_sec
    hdrs4 = [
        "Lake Arm", "Events (N)", "Identified Causal Order", "Role of Specific Conductance (W)",
        "Laplace LL Gap vs #2 DAG", "Adjustment Set for Total Effect", "Causal Slope beta_b (ug/L per t/yr)",
    ]
    for c, h in enumerate(hdrs4, start=1):
        ws4.cell(row=5, column=c, value=h)
    arm_meta = [
        ("North", "Confounder (W -> U, W -> Y)", "Adjust for W (Y ~ U + W)"),
        ("East", "Collider (U -> W, Y -> W)", "Omit W (Y ~ U)"),
        ("South", "Mediator (U -> W -> Y)", "Omit W for total effect (Y ~ U)"),
    ]
    for idx, (arm, role, adj) in enumerate(arm_meta):
        r = 6 + idx
        ws4.cell(row=r, column=1, value=arm)
        ws4.cell(row=r, column=2, value=core.N_ARM_EVENTS)
        ws4.cell(row=r, column=3, value=diag["dags_gold"][arm])
        ws4.cell(row=r, column=4, value=role)
        ws4.cell(row=r, column=5, value=round(float(diag["gaps_gold"][arm]), 1))
        ws4.cell(row=r, column=6, value=adj)
        ws4.cell(row=r, column=7, value=round(float(diag["betas_gold"][arm]), 4))
        ws4.cell(row=r, column=2).number_format = "#,##0"
        ws4.cell(row=r, column=5).number_format = "#,##0.0"
        ws4.cell(row=r, column=7).number_format = "0.000"
    style_table(ws4, 5, 8, 7)

    # Higher-order distribution summary
    ws4["A10"] = "Second-Order Equivalence and Higher-Order Non-Gaussianity Diagnostics"
    ws4["A10"].font = f_sec
    for c, h in enumerate(["Lake Arm", "R^2 (Y ~ U)", "R^2 (Y ~ U + W)", "Excess Kurtosis (U, W, Y)", "Multiple OLS Slope (with W)", "Bivariate Slope (no W)"], start=1):
        ws4.cell(row=11, column=c, value=h)
    for idx, arm in enumerate(core.ARMS):
        r = 12 + idx
        U, W, Y = world["arms_data"][arm]
        ru, _ = core._ols_resid(Y, U[:, None])
        ruw, _ = core._ols_resid(Y, np.column_stack([U, W]))
        r2u = 1.0 - float(np.var(ru) / np.var(Y))
        r2uw = 1.0 - float(np.var(ruw) / np.var(Y))
        ek = ", ".join(f"{float(core.stats.kurtosis(x)):.2f}" for x in (U, W, Y))
        ws4.cell(row=r, column=1, value=arm)
        ws4.cell(row=r, column=2, value=round(r2u, 3))
        ws4.cell(row=r, column=3, value=round(r2uw, 3))
        ws4.cell(row=r, column=4, value=ek)
        ws4.cell(row=r, column=5, value=round(float(diag["r3"]["mult_ols"][arm]), 3))
        ws4.cell(row=r, column=6, value=round(float(diag["r3"]["biv_ols"][arm]), 3))
        for col in (2, 3, 5, 6):
            ws4.cell(row=r, column=col).number_format = "0.000"
    style_table(ws4, 11, 14, 6)
    set_widths(ws4, [14, 14, 24, 30, 24, 30, 30])
    ws4.freeze_panes = "A6"

    # ------------------------------------------------------------------
    # Sheet 5: Methodology & Notes
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Methodology & Notes")
    ws5["A1"] = "Data Harmonization, Estimator Specification, and Alternative Method Context"
    ws5["A1"].font = f_title
    ws5["A2"] = "Tallowmere Basin Authority | FY2027/28 Technical Evaluation Notes"
    ws5["A2"].font = f_sub

    ws5["A4"] = "1. Data Hygiene & Calibration Adjustments Executed"
    ws5["A4"].font = f_sec
    for c, h in enumerate(["Archive File", "Transition / QA Issue", "Adjustment Applied", "Authoritative Register"], start=1):
        ws5.cell(row=5, column=c, value=h)
    hygiene_rows = [
        ("main_weir_geochemistry_2021_2025.csv", "148 scheduled acid-flush blackout rows (MAINT_FLUSH)", "Excluded from stream mixing samples", "geochemistry_sensor_qa_log.json"),
        ("main_weir_geochemistry_2021_2025.csv", "400 blind laboratory replicate splits (BLIND_SPLIT)", "Separated from mixing mean; used to certify sigma_lab = 0.080", "geochemistry_sensor_qa_log.json"),
        ("main_weir_geochemistry_2021_2025.csv", "Pre-2021-07-01 GEO-M1 VSMOW isotope offset", "Subtracted 1.80 permil from d18o_po4_permil", "geochemistry_sensor_qa_log.json / SQLite"),
        ("subsurface_gauging_network_2019_2025.csv", "Telemetry unit cutover on 2021-07-01 (m3_s)", "Multiplied post-cutover flows by 86.4 to ML/d", "karst_gauge_calibration.xlsx"),
        ("subsurface_gauging_network_2019_2025.csv", "North Spring firmware REV-2A datum offset pre-2020-04-01", "Subtracted 4.2 ML/d from north_spring_outflow", "karst_gauge_calibration.xlsx / SQLite"),
        ("arm_hydrochemistry_events_2016_2025.ndjson", "Pre-2020-07-01 orthophosphate reporting basis (PO4_BASIS)", "Divided inflow load and outlet DRP by 3.066185 (94.9714/30.9738)", "hydrochem_protocol_shifts.xlsx / SQLite"),
    ]
    for idx, row in enumerate(hygiene_rows, start=6):
        for c, val in enumerate(row, start=1):
            ws5.cell(row=idx, column=c, value=val)
    style_table(ws5, 5, 11, 4)

    ws5["A13"] = "2. Estimator Robustness Across Alternative Specifications"
    ws5["A13"].font = f_sec
    for c, h in enumerate(["Analysis Module", "Primary Estimator", "Alternative Valid Specifications Checked", "Spread Across Valid Variants", "Why Standard Shortcuts Diverge"], start=1):
        ws5.cell(row=14, column=c, value=h)
    meth_rows = [
        ("Sector Geochemistry", "Quadratic-hinge SISAL / MVES in 3D PCA subspace",
         "Huber-hinge SISAL, softplus-hinge SISAL, multi-start initializations, split halves",
         "Kestrel 81.96-83.78; Cinder 79.76-82.38; Gorse 118.97-122.07 t P/yr",
         "No pure-source samples arrive at Main Weir; NMF/PMF and VCA shrink vertices asymmetrically inward"),
        ("Karst Conduit Flows", "Cao et al. (2000) Power-Law Gaussian Quasi-MLE",
         "Fixed c=2.0 constant-CV QMLE, cross-covariance margin closure Cov(R,C)^(1/c), split halves",
         "GS 22.47-22.75%; GE 62.40-64.03%; CN 29.34-30.61%; KN 74.64-76.97%",
         "Constant-CV flows scale variance as lam^2; NNLS regression recovers squared variance shares and Vardi c=1 fails LR test"),
        ("Lake Arm Sensitivities", "6-DAG Laplace DirectLiNGAM causal-order discovery",
         "Student-t(5), Student-t(7), GenNorm(1.2), 4th-order k22 cumulant independence, Huber slope",
         "North 0.621-0.629; East 1.257-1.271; South 1.206-1.215 ug/L per t/yr",
         "Conductance boosts R^2 in every arm despite playing opposite roles (confounder North, collider East, mediator South)"),
    ]
    for idx, row in enumerate(meth_rows, start=15):
        for c, val in enumerate(row, start=1):
            ws5.cell(row=idx, column=c, value=val)
    style_table(ws5, 14, 17, 5)
    set_widths(ws5, [38, 36, 44, 42, 48])
    ws5.freeze_panes = "A6"

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Alicia Boone",
        last_by="Robert Henson",
        created="2026-07-02T01:15:00Z",
        modified="2026-07-02T06:42:00Z",
        title="Lake Tallowmere FY2027/28 Dissolved Reactive Phosphorus Evaluation",
        excel=True,
        company=ORG,
    )
    return path


def write_figures_json(gen_dir, world, spec, diag, ranked):
    path = os.path.join(gen_dir, "figures.json")
    s1_arr = np.array([v[1] for v in diag["s1_vars"]])
    s2_arr = np.array([100.0 * v[1] for v in diag["s2_vars"]])
    s3_n = [v[1]["North"] for v in diag["s3_vars"]]
    s3_e = [v[1]["East"] for v in diag["s3_vars"]]
    s3_s = [v[1]["South"] for v in diag["s3_vars"]]

    Y_p = world["Y_geo"][:, world["dup_idx"]]
    Y_d = world["Y_geo_dup"]
    dup_sd = float(np.mean(np.std(Y_p - Y_d, axis=1, ddof=1) / np.sqrt(2.0)))
    _, sv, _ = np.linalg.svd(world["Y_geo"] - world["Y_geo"].mean(axis=1, keepdims=True), full_matrices=False)
    sv_rms = [round(float(x / np.sqrt(core.N_GEO_SAMPLES)), 4) for x in sv]

    # Arm R^2 and kurtosis stats
    arm_stats = {}
    for arm in core.ARMS:
        U, W, Y = world["arms_data"][arm]
        ru, _ = core._ols_resid(Y, U[:, None])
        ruw, _ = core._ols_resid(Y, np.column_stack([U, W]))
        arm_stats[arm] = {
            "r2_u": round(1.0 - float(np.var(ru) / np.var(Y)), 3),
            "r2_uw": round(1.0 - float(np.var(ruw) / np.var(Y)), 3),
            "skew_u": round(float(core.stats.skew(U)), 3),
            "skew_w": round(float(core.stats.skew(W)), 3),
            "skew_y": round(float(core.stats.skew(Y)), 3),
            "kurt_u": round(float(core.stats.kurtosis(U)), 2),
            "kurt_w": round(float(core.stats.kurtosis(W)), 2),
            "kurt_y": round(float(core.stats.kurtosis(Y)), 2),
        }

    lr_chi2 = round(float(2.0 * core.T_KARST * (diag["nll_c1"] - diag["nll_gold"])), 1)
    fal = spec["falsification"]

    figs = {
        "recommended_proposal": "Gorse-South Bioreactor",
        "step1_loads": {
            "Kestrel": round(float(diag["golden_loads"][0]), 2),
            "Cinder": round(float(diag["golden_loads"][1]), 2),
            "Gorse": round(float(diag["golden_loads"][2]), 2),
        },
        "step1_alpine_load": round(float(diag["golden_loads"][3]), 2),
        "step1_shares_pct": {
            "Kestrel": round(float(100.0 * diag["w_gold"][0]), 2),
            "Cinder": round(float(100.0 * diag["w_gold"][1]), 2),
            "Gorse": round(float(100.0 * diag["w_gold"][2]), 2),
            "Alpine": round(float(100.0 * diag["w_gold"][3]), 2),
        },
        "step2_shares_pct": {
            "gorse_south": round(float(100.0 * diag["golden_shares"][2, 2]), 2),
            "gorse_east": round(float(100.0 * diag["golden_shares"][2, 1]), 2),
            "cinder_north": round(float(100.0 * diag["golden_shares"][1, 0]), 2),
            "kestrel_north": round(float(100.0 * diag["golden_shares"][0, 0]), 2),
        },
        "step2_shares_frac": {
            "gorse_south": round(float(diag["golden_shares"][2, 2]), 4),
            "gorse_east": round(float(diag["golden_shares"][2, 1]), 4),
            "cinder_north": round(float(diag["golden_shares"][1, 0]), 4),
            "kestrel_north": round(float(diag["golden_shares"][0, 0]), 4),
        },
        "step2_all_flows_mld": [[round(float(x), 2) for x in row] for row in diag["L_gold"]],
        "step2_all_shares_pct": [[round(float(100.0 * x), 2) for x in row] for row in diag["golden_shares"]],
        "step2_diagnostics": {
            "c_gold": round(float(diag["c_gold"]), 4),
            "phi_gold": round(float(diag["phi_gold"]), 4),
            "c_mc": round(float(diag["c_mc"]), 4),
            "lr_chi2_vs_c1": lr_chi2,
            "cov_frob_golden": round(float(fal["golden"]), 5),
            "cov_frob_nnls": round(float(fal["rivals"]["constrained_nnls"]), 4),
            "cov_frob_vardi": round(float(fal["rivals"]["vardi_poisson_c1"]), 4),
            "cov_frob_ipfp": round(float(fal["rivals"]["ipfp_proportional"]), 4),
            "nnls_vs_cao_ratio": round(float(fal["rivals"]["constrained_nnls"] / fal["golden"]), 1),
        },
        "step3_betas": {
            "North": round(float(diag["betas_gold"]["North"]), 4),
            "East": round(float(diag["betas_gold"]["East"]), 4),
            "South": round(float(diag["betas_gold"]["South"]), 4),
        },
        "step3_ll_gaps": {k: round(float(v), 1) for k, v in diag["gaps_gold"].items()},
        "step3_arm_stats": arm_stats,
        "combine_yields": {r["proposal_name"]: round(r["abatement_yield_ug_l_per_aud_m"], 4) for r in ranked},
        "combine_margin": {
            "lead_over_2nd": round(ranked[0]["abatement_yield_ug_l_per_aud_m"] - ranked[1]["abatement_yield_ug_l_per_aud_m"], 4),
            "lead_pct": round(100.0 * (ranked[0]["abatement_yield_ug_l_per_aud_m"] / ranked[1]["abatement_yield_ug_l_per_aud_m"] - 1.0), 1),
        },
        "variant_ranges": {
            "L_kestrel": [round(float(s1_arr[:, 0].min()), 2), round(float(s1_arr[:, 0].max()), 2)],
            "L_cinder": [round(float(s1_arr[:, 1].min()), 2), round(float(s1_arr[:, 1].max()), 2)],
            "L_gorse": [round(float(s1_arr[:, 2].min()), 2), round(float(s1_arr[:, 2].max()), 2)],
            "f_gorse_south": [round(float(s2_arr[:, 2, 2].min()), 2), round(float(s2_arr[:, 2, 2].max()), 2)],
            "f_gorse_east": [round(float(s2_arr[:, 2, 1].min()), 2), round(float(s2_arr[:, 2, 1].max()), 2)],
            "f_cinder_north": [round(float(s2_arr[:, 1, 0].min()), 2), round(float(s2_arr[:, 1, 0].max()), 2)],
            "f_kestrel_north": [round(float(s2_arr[:, 0, 0].min()), 2), round(float(s2_arr[:, 0, 0].max()), 2)],
            "beta_north": [round(float(min(s3_n)), 4), round(float(max(s3_n)), 4)],
            "beta_east": [round(float(min(s3_e)), 4), round(float(max(s3_e)), 4)],
            "beta_south": [round(float(min(s3_s)), 4), round(float(max(s3_s)), 4)],
        },
        "valid_route_examples": {
            "huber_c2_t5_yields": {k: round(float(v), 4) for k, v in core.compute_yields(diag["s1_vars"][3][1], diag["s2_vars"][1][1], diag["s3_vars"][1][1]).items()},
            "softplus_mc_k22_yields": {k: round(float(v), 4) for k, v in core.compute_yields(diag["s1_vars"][5][1], diag["s2_vars"][2][1], diag["s3_vars"][4][1]).items()},
            "huber_mcipfp_gn_yields": {k: round(float(v), 4) for k, v in core.compute_yields(diag["s1_vars"][4][1], diag["s2_vars"][3][1], diag["s3_vars"][3][1]).items()},
            "init15_c205_huber_yields": {k: round(float(v), 4) for k, v in core.compute_yields(diag["s1_vars"][9][1], diag["s2_vars"][7][1], diag["s3_vars"][5][1]).items()},
            "split_half1_yields": {k: round(float(v), 4) for k, v in core.compute_yields(diag["s1_vars"][7][1], diag["s2_vars"][4][1], diag["s3_vars"][7][1]).items()},
        },
        "rivals": {
            "nmf_loads": [round(float(x), 2) for x in diag["r1"]["nmf"][2]],
            "vca_loads": [round(float(x), 2) for x in diag["r1"]["vca"][2]],
            "nnls_shares_pct": {
                "gorse_south": round(float(100.0 * diag["r2"]["nnls"][1][2, 2]), 2),
                "gorse_east": round(float(100.0 * diag["r2"]["nnls"][1][2, 1]), 2),
                "cinder_north": round(float(100.0 * diag["r2"]["nnls"][1][1, 0]), 2),
                "kestrel_north": round(float(100.0 * diag["r2"]["nnls"][1][0, 0]), 2),
            },
            "vardi_shares_pct": {
                "gorse_south": round(float(100.0 * diag["r2"]["vardi"][1][2, 2]), 2),
                "gorse_east": round(float(100.0 * diag["r2"]["vardi"][1][2, 1]), 2),
                "cinder_north": round(float(100.0 * diag["r2"]["vardi"][1][1, 0]), 2),
                "kestrel_north": round(float(100.0 * diag["r2"]["vardi"][1][0, 0]), 2),
            },
            "ipfp_shares_pct": {
                "gorse_south": round(float(100.0 * diag["r2"]["ipfp"][1][2, 2]), 2),
                "gorse_east": round(float(100.0 * diag["r2"]["ipfp"][1][2, 1]), 2),
                "cinder_north": round(float(100.0 * diag["r2"]["ipfp"][1][1, 0]), 2),
                "kestrel_north": round(float(100.0 * diag["r2"]["ipfp"][1][0, 0]), 2),
            },
            "mult_ols_betas": {k: round(float(v), 4) for k, v in diag["r3"]["mult_ols"].items()},
            "huber_mult_betas": {k: round(float(v), 4) for k, v in diag["r3"]["huber_mult"].items()},
            "biv_ols_betas": {k: round(float(v), 4) for k, v in diag["r3"]["biv_ols"].items()},
            "rigorous_yields": {m: round(float(spec["members"][m]["routes"]["rigorous"]), 4) for m in core.PROPOSALS},
            "reflex_yields": {m: round(float(spec["lattice"]["S1+S2+S3"][m]), 4) for m in core.PROPOSALS},
            "vca_vardi_biv_yields": {
                m: round(float(v), 4) for m, v in core.compute_yields(diag["r1"]["vca"][2], diag["r2"]["vardi"][1], diag["r3"]["biv_ols"]).items()
            },
        },
        "bands": {
            f["id"]: [round(float(f["band"][0]), 4), round(float(f["band"][1]), 4)]
            for f in spec["figures"]
        },
        "constants": {
            "total_drp_load_tpy": core.TOTAL_DRP_LOAD_TPY,
            "n_geo_routine": core.N_GEO_SAMPLES,
            "n_geo_blind_splits": 400,
            "n_geo_maint_blackouts": 148,
            "n_geo_total_rows": 10548,
            "sigma_lab_dup": round(dup_sd, 4),
            "sv_rms": sv_rms,
            "geo_m1_offset_permil": pack.GEO_M1_D18O_OFFSET,
            "t_karst": core.T_KARST,
            "mld_per_m3s": pack.MLD_PER_M3S,
            "north_rev2a_offset_mld": pack.NORTH_SPRING_REV2A_OFFSET_MLD,
            "n_arm_events_each": core.N_ARM_EVENTS,
            "n_arm_events_total": 3 * core.N_ARM_EVENTS,
            "po4_to_p_factor": round(pack.PO4_TO_P_FACTOR, 6),
            "po4_molar_mass": 94.9714,
            "p_atomic_mass": 30.9738,
            "proposals_eta": {p["code"]: p["eta"] for p in core.PROPOSALS.values()},
            "proposals_eta_pct": {p["code"]: round(100.0 * p["eta"], 1) for p in core.PROPOSALS.values()},
            "proposals_cost_aud_m": {p["code"]: p["cost_aud_m"] for p in core.PROPOSALS.values()},
            "annual_weir_loads": [r[2] for r in pack.ANNUAL_WEIR_LOADS],
            "mean_inflow_mld": round(float(world["R_karst"].sum(axis=0).mean()), 2),
            "variant_c_205": 2.05,
            "pct_base": 100.0,
            "sisal_lambda": 15000.0,
            "sisal_noise_tol": 0.010,
            "sisal_init_expand": [1.20, 1.35, 1.50],
            "split_half_counts": [5000, 10000, 3500],
            "nmf_seed": 42,
        },
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(figs, fh, indent=2)
        fh.write("\n")
    return path, figs


def write_effort_json(gen_dir, target_dir, world, spec, diag, figs):
    path = os.path.join(gen_dir, "effort.json")

    # Compute the actual quick pass on Step 3 (uncleaned PO4_BASIS-mixed raw NDJSON multiple OLS -> misses all 3 arms!)
    arm_raw = {a: ([], [], []) for a in core.ARMS}
    with open(os.path.join(target_dir, "arm_hydrochemistry_events_2016_2025.ndjson"), encoding="utf-8") as fh:
        for line in fh:
            obj = json.loads(line)
            a = obj["arm_name"]
            arm_raw[a][0].append(obj["arm_inflow_drp_load_t_yr"])
            arm_raw[a][1].append(obj["specific_conductance_us_cm"])
            arm_raw[a][2].append(obj["outlet_drp_conc_ug_l"])
    quick_betas = {}
    for arm in core.ARMS:
        U, W, Y = [np.array(v) for v in arm_raw[arm]]
        _, b = core._ols_resid(Y, np.column_stack([U, W]))
        quick_betas[arm] = round(float(b[1]), 4)

    # Golden & rival dicts matching figures.json keys
    r1_gold = figs["step1_loads"]
    r1_quick = {
        "Kestrel": round(float(diag["r1"]["direct"][2][0]), 2),
        "Cinder": round(float(diag["r1"]["direct"][2][1]), 2),
        "Gorse": round(float(diag["r1"]["direct"][2][2]), 2),
    }
    r1_careful = {
        "Kestrel": round(float(diag["r1"]["nmf"][2][0]), 2),
        "Cinder": round(float(diag["r1"]["nmf"][2][1]), 2),
        "Gorse": round(float(diag["r1"]["nmf"][2][2]), 2),
    }

    r2_gold = figs["step2_shares_pct"]
    r2_quick = figs["rivals"]["ipfp_shares_pct"]
    r2_careful = figs["rivals"]["nnls_shares_pct"]

    r3_gold = figs["step3_betas"]
    r3_careful = figs["rivals"]["mult_ols_betas"]

    def _band_map(d):
        return {k: [round(v * 0.95, 4), round(v * 1.05, 4)] for k, v in d.items()}

    # Quick pass call on raw quick estimates
    q_loads = np.array([r1_quick["Kestrel"], r1_quick["Cinder"], r1_quick["Gorse"], 380.0 - sum(r1_quick.values())])
    q_shares = diag["r2"]["ipfp"][1]
    q_yields = core.compute_yields(q_loads, q_shares, quick_betas)
    quick_call = max(q_yields, key=q_yields.get)

    s1_drop_ans = max(spec["lattice"]["S1"], key=spec["lattice"]["S1"].get)
    s2_drop_ans = max(spec["lattice"]["S2"], key=spec["lattice"]["S2"].get)
    s3_drop_ans = max(spec["lattice"]["S3"], key=spec["lattice"]["S3"].get)
    s1_alone_ans = max(spec["lattice"]["S2+S3"], key=spec["lattice"]["S2+S3"].get)
    s2_alone_ans = max(spec["lattice"]["S1+S3"], key=spec["lattice"]["S1+S3"].get)
    s3_alone_ans = max(spec["lattice"]["S1+S2"], key=spec["lattice"]["S1+S2"].get)
    reflex_ans = max(spec["lattice"]["S1+S2+S3"], key=spec["lattice"]["S1+S2+S3"].get)

    # Perturbations (+/-5% on each fitted step input around golden; check winner stays Gorse-South Bioreactor)
    pert_list = []
    for label, mult_l, mult_s, mult_b in [
        ("Gorse Horticulture load -5%", [1.0, 1.0, 0.95, 1.0], np.ones((3, 3)), {"North": 1.0, "East": 1.0, "South": 1.0}),
        ("Gorse Horticulture load +5%", [1.0, 1.0, 1.05, 1.0], np.ones((3, 3)), {"North": 1.0, "East": 1.0, "South": 1.0}),
        ("Gorse->South conduit share -5%", [1.0, 1.0, 1.0, 1.0], np.array([[1,1,1],[1,1,1],[1,1,0.95]], float), {"North": 1.0, "East": 1.0, "South": 1.0}),
        ("Gorse->East conduit share +5%", [1.0, 1.0, 1.0, 1.0], np.array([[1,1,1],[1,1,1],[1,1.05,1]], float), {"North": 1.0, "East": 1.0, "South": 1.0}),
        ("South Arm causal sensitivity -5%", [1.0, 1.0, 1.0, 1.0], np.ones((3, 3)), {"North": 1.0, "East": 1.0, "South": 0.95}),
        ("North Arm causal sensitivity +5%", [1.0, 1.0, 1.0, 1.0], np.ones((3, 3)), {"North": 1.05, "East": 1.0, "South": 1.0}),
    ]:
        L_p = diag["golden_loads"] * np.array(mult_l)
        S_p = diag["golden_shares"] * mult_s
        B_p = {a: diag["betas_gold"][a] * mult_b[a] for a in core.ARMS}
        yp = core.compute_yields(L_p, S_p, B_p)
        pert_list.append({"input": label, "answer": max(yp, key=yp.get)})

    # Golden family (6 diverse valid routes across SISAL/Cao/DirectLiNGAM)
    fam_combos = [
        ("Quadratic SISAL + Cao free-c QMLE + Laplace DirectLiNGAM (golden)", 0, 0, 0),
        ("Huber SISAL + Cao c=2.0 QMLE + Student-t5 DirectLiNGAM", 3, 1, 1),
        ("Softplus SISAL + Cross-covariance margin closure + k22 DirectLiNGAM", 5, 2, 4),
        ("Huber SISAL (400) + IPFP-polished margin closure + GenNorm DirectLiNGAM", 4, 3, 3),
        ("Multi-init SISAL + Cao c=2.05 + Huber-slope DirectLiNGAM", 9, 7, 5),
        ("Split-half 1 SISAL + Split-half 1 Cao QMLE + Split-half 1 DirectLiNGAM", 7, 4, 7),
    ]
    golden_family = []
    for name, i1, i2, i3 in fam_combos:
        y = core.compute_yields(diag["s1_vars"][i1][1], diag["s2_vars"][i2][1], diag["s3_vars"][i3][1])
        golden_family.append({"name": name, "answer": max(y, key=y.get)})

    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Upstream sector annual DRP loads via minimum-volume simplex unmixing", "hard": True, "share": 25.0},
            "R2": {"title": "Subsurface karst conduit delivery fractions via power-law network tomography", "hard": True, "share": 25.0},
            "R3": {"title": "Lake-arm causal DRP sensitivities via 3-node non-Gaussian DAG discovery", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Upstream sector annual DRP loads",
                "step": "R1",
                "graded_as": "Step 1 result",
                "figure": "step1_loads",
                "depends": [],
                "golden": r1_gold,
                "bands": _band_map(r1_gold),
                "partly_share": 0.5,
                "precedent": ["L08", "N30"],
                "passes": {
                    "quick": r1_quick,
                    "careful": r1_careful,
                    "thorough": r1_gold,
                },
            },
            {
                "id": "R2",
                "name": "Subsurface karst conduit delivery fractions",
                "step": "R2",
                "graded_as": "Step 2 result",
                "figure": "step2_shares_pct",
                "depends": [],
                "golden": r2_gold,
                "bands": _band_map(r2_gold),
                "partly_share": 0.5,
                "precedent": ["L28", "N01"],
                "passes": {
                    "quick": r2_quick,
                    "careful": r2_careful,
                    "thorough": r2_gold,
                },
            },
            {
                "id": "R3",
                "name": "Lake-arm causal DRP concentration sensitivities",
                "step": "R3",
                "graded_as": "Step 3 result",
                "figure": "step3_betas",
                "depends": [],
                "golden": r3_gold,
                "bands": _band_map(r3_gold),
                "partly_share": 0.33,
                "precedent": ["L26", "L01", "L29"],
                "passes": {
                    "quick": quick_betas,
                    "careful": r3_careful,
                    "thorough": r3_gold,
                },
            },
            {
                "id": "R4",
                "name": "FY2027/28 remediation proposal recommendation",
                "graded_as": "Recommendation",
                "figure": "recommended_proposal",
                "depends": ["R1", "R2", "R3"],
                "golden": "Gorse-South Bioreactor",
                "precedent": ["L11", "L08", "L28"],
                "passes": {
                    "quick": quick_call,
                    "careful": reflex_ans,
                    "thorough": "Gorse-South Bioreactor",
                },
            },
        ],
        "hints": [
            {
                "sentence": "No pure-source geochemical sample exists at Tallowmere Main Weir, so exterior end-members must be recovered from the minimum-volume enclosing simplex facets.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Subsurface karst conduit flows follow constant-CV quadratic variance scaling, so margin regression recovers squared variance shares rather than mean flow shares.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Specific conductance has a different causal role in each lake arm (confounder, collider, or mediator), requiring 3-node non-Gaussian causal-order discovery.",
                "rescues": ["R3"],
            },
        ],
        "routes": [
            {"name": "Golden (SISAL + Cao QMLE + DirectLiNGAM)", "answer": "Gorse-South Bioreactor", "golden": True},
            {"name": "Reflex / Rigorous standard (NMF + NNLS + Multiple OLS)", "answer": reflex_ans},
            {"name": "S1 dropped alone (NMF + Cao + DirectLiNGAM)", "answer": s1_drop_ans},
            {"name": "S2 dropped alone (SISAL + NNLS + DirectLiNGAM)", "answer": s2_drop_ans},
            {"name": "S3 dropped alone (SISAL + Cao + Multiple OLS)", "answer": s3_drop_ans},
            {"name": "Direct route (Dominant tracer + IPFP + Bivariate OLS)", "answer": max({m: spec["members"][m]["routes"]["direct"] for m in core.PROPOSALS}, key=lambda m: spec["members"][m]["routes"]["direct"])},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": "Gorse-South Bioreactor",
            "golden_family": golden_family,
            "perturbations": pert_list,
        },
        "factorial": {
            "profile": "each",
            "golden_answer": "Gorse-South Bioreactor",
            "reflex_route": {"answer": reflex_ans},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Minimum-volume enclosing simplex unmixing (no pure pixels)",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L08", "N30"],
                    "dropped": {"answer": s1_drop_ans, "results_moved": ["R1"]},
                    "alone": {"answer": s1_alone_ans, "results_rescued": ["R1"]},
                },
                {
                    "id": "S2",
                    "name": "Power-law constant-CV karst network flow tomography (Cao QMLE)",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L28", "N01"],
                    "dropped": {"answer": s2_drop_ans, "results_moved": ["R2"]},
                    "alone": {"answer": s2_alone_ans, "results_rescued": ["R2"]},
                },
                {
                    "id": "S3",
                    "name": "Zero-skew 3-node DirectLiNGAM arm DAG disambiguation",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L26", "L01", "L29"],
                    "dropped": {"answer": s3_drop_ans, "results_moved": ["R3"]},
                    "alone": {"answer": s3_alone_ans, "results_rescued": ["R3"]},
                },
            ],
            "pairs": [
                {"steps": ["R1", "R2"], "answer": max(spec["lattice"]["S1+S2"], key=spec["lattice"]["S1+S2"].get)},
                {"steps": ["R1", "R3"], "answer": max(spec["lattice"]["S1+S3"], key=spec["lattice"]["S1+S3"].get)},
                {"steps": ["R2", "R3"], "answer": max(spec["lattice"]["S2+S3"], key=spec["lattice"]["S2+S3"].get)},
            ],
        },
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(effort, fh, indent=2)
        fh.write("\n")
    return path, effort


def write_metadata_json(task_dir):
    path = os.path.join(task_dir, "metadata.json")
    meta = {
        "task": "task23",
        "architecture": 2,
        "world": "Tallowmere Basin Authority (Tasmania, Australia, AUD)",
        "as_of": AS_OF,
        "license": "Synthetic catchment dataset authored under CC-BY-4.0 for benchmark evaluation",
        "files": [
            {
                "name": "subsurface_gauging_network_2019_2025.csv",
                "category": "hydrometric_telemetry",
                "format": "csv",
                "rows": 20000,
                "source": "Synthetic telemetry generated by task23/generator/pack.py from core.py",
                "pull_date": "2026-06-18",
                "license": "CC-BY-4.0",
            },
            {
                "name": "main_weir_geochemistry_2021_2025.csv",
                "category": "geochemical_assays",
                "format": "csv",
                "rows": 10548,
                "source": "Synthetic LIMS export generated by task23/generator/pack.py from core.py",
                "pull_date": "2026-06-21",
                "license": "CC-BY-4.0",
            },
            {
                "name": "arm_hydrochemistry_events_2016_2025.ndjson",
                "category": "synoptic_limnology",
                "format": "ndjson",
                "rows": 18000,
                "source": "Synthetic synoptic buoy event stream generated by task23/generator/pack.py from core.py",
                "pull_date": "2026-06-23",
                "license": "CC-BY-4.0",
            },
            {
                "name": "tallowmere_station_register.sqlite",
                "category": "reference_register",
                "format": "sqlite",
                "rows": 26,
                "source": "Synthetic SQLite registry generated by task23/generator/pack.py",
                "pull_date": "2026-06-12",
                "license": "CC-BY-4.0",
            },
            {
                "name": "geochemistry_sensor_qa_log.json",
                "category": "qa_calibration",
                "format": "json",
                "rows": 6,
                "source": "Synthetic laboratory QA schedule generated by task23/generator/pack.py",
                "pull_date": "2026-06-08",
                "license": "CC-BY-4.0",
            },
            {
                "name": "karst_gauge_calibration.xlsx",
                "category": "qa_calibration",
                "format": "xlsx",
                "rows": 11,
                "source": "Synthetic hydrometric calibration workbook generated by task23/generator/pack.py",
                "pull_date": "2026-02-11",
                "license": "CC-BY-4.0",
            },
            {
                "name": "hydrochem_protocol_shifts.xlsx",
                "category": "qa_calibration",
                "format": "xlsx",
                "rows": 7,
                "source": "Synthetic limnology protocol register generated by task23/generator/pack.py",
                "pull_date": "2026-03-04",
                "license": "CC-BY-4.0",
            },
            {
                "name": "weir_annual_load_summary_2021_2025.csv",
                "category": "published_series",
                "format": "csv",
                "rows": 5,
                "source": "Synthetic annual weir load summary generated by task23/generator/pack.py",
                "pull_date": "2026-03-27",
                "license": "CC-BY-4.0",
            },
            {
                "name": "tallowmere_water_quality_directive_2026.pdf",
                "category": "governing_document",
                "format": "pdf",
                "rows": 0,
                "source": "Synthetic statutory directive rendered via LibreOffice Writer (officepdf.py)",
                "pull_date": "2026-04-14",
                "license": "CC-BY-4.0",
            },
            {
                "name": "fy27_capital_remediation_tender_schedule.pdf",
                "category": "governing_document",
                "format": "pdf",
                "rows": 0,
                "source": "Synthetic capital tender schedule rendered via LibreOffice Writer (officepdf.py)",
                "pull_date": "2026-05-19",
                "license": "CC-BY-4.0",
            },
            {
                "name": "riparian_bird_transect_counts_2021_2025.csv",
                "category": "ecological_monitoring",
                "format": "csv",
                "rows": 360,
                "source": "Synthetic avian transect archive generated by task23/generator/pack.py",
                "pull_date": "2026-06-05",
                "license": "CC-BY-4.0",
            },
            {
                "name": "lake_bathymetry_sediment_cores_2022.json",
                "category": "bathymetry_geology",
                "format": "json",
                "rows": 48,
                "source": "Synthetic sediment core survey generated by task23/generator/pack.py",
                "pull_date": "2026-05-07",
                "license": "CC-BY-4.0",
            },
            {
                "name": "tallowmere_boat_ramp_counters_2023_2025.csv",
                "category": "recreational_usage",
                "format": "csv",
                "rows": 1096,
                "source": "Synthetic boat ramp counter series generated by task23/generator/pack.py",
                "pull_date": "2026-06-15",
                "license": "CC-BY-4.0",
            },
        ],
        "distractor_files": [
            "riparian_bird_transect_counts_2021_2025.csv",
            "lake_bathymetry_sediment_cores_2022.json",
            "tallowmere_boat_ramp_counters_2023_2025.csv",
        ],
        "stated_inputs": [
            "380.0", "380", "3.066185", "30.9738", "94.9714", "1.80", "86.4", "4.2",
            "0.44", "0.42", "0.45", "0.40", "6.40", "20.80", "3.60", "8.20", "100",
        ],
        "field_terms": [
            "dissolved reactive phosphorus", "DRP", "d15N", "87Sr/86Sr", "d18O_PO4", "Mg/Ca",
            "VSMOW", "karst conduit", "recharge weir", "spring outlet", "specific conductance",
            "orthophosphate", "elemental phosphorus", "abatement yield", "compliance zone",
        ],
    }
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return path


def build_deliverables(task_dir, golden_dir, target_dir, world, spec, diag, write_meta=True):
    os.makedirs(golden_dir, exist_ok=True)
    ranked = _ranked_rows(diag)
    csv_p = write_golden_csv(golden_dir, ranked)
    xlsx_p = write_golden_xlsx(golden_dir, world, diag, ranked)
    if write_meta:
        gen_dir = os.path.join(task_dir, "generator")
        _, figs = write_figures_json(gen_dir, world, spec, diag, ranked)
        write_effort_json(gen_dir, target_dir, world, spec, diag, figs)
        write_metadata_json(task_dir)
    return [csv_p, xlsx_p], ranked
