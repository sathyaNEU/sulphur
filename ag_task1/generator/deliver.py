#!/usr/bin/env python3
"""Build golden deliverables for ag_task1 v5:
  1. pinheiros_2027_strategy_allocation_model.xlsx (6 domain-native tabs, Calc-cached <v> formulas, BarChart)
  2. pinheiros_2027_strategy_funding_schedule.csv (treasury booking allocation schedule)
  3. ag_task1/golden.zip (deterministic archive with distinct America/Sao_Paulo timestamps)
"""
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import lxml.etree as ET
import zipfile
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import postprocess  # noqa: E402

BRT = ZoneInfo("America/Sao_Paulo")


def _recalc_with_calc(xlsx_path):
    """Recalculate all Excel formulas via headless LibreOffice Calc and inject cached <v> values into openpyxl XML."""
    with tempfile.TemporaryDirectory(prefix="calc_ag1v5_") as tmp:
        res = subprocess.run(
            ["soffice", "--headless", "--convert-to", "xlsx", "--outdir", tmp, xlsx_path],
            capture_output=True, text=True, check=True,
        )
        out_fp = os.path.join(tmp, os.path.basename(xlsx_path))
        assert os.path.isfile(out_fp), f"Calc output missing: {res.stdout} {res.stderr}"
        wb_f = openpyxl.load_workbook(xlsx_path, data_only=False)
        wb_v = openpyxl.load_workbook(out_fp, data_only=True)
        sheet_vals = {}
        for idx, sn in enumerate(wb_f.sheetnames, start=1):
            ws_f, ws_v = wb_f[sn], wb_v[sn]
            cv = {}
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_v[cell.coordinate].value
                        if val is not None:
                            cv[cell.coordinate] = val
            sheet_vals[f"xl/worksheets/sheet{idx}.xml"] = cv

        ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        tmp_out = os.path.join(tmp, "cached.xlsx")
        with zipfile.ZipFile(xlsx_path, "r") as zin, zipfile.ZipFile(tmp_out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                raw = zin.read(item.filename)
                if item.filename in sheet_vals and sheet_vals[item.filename]:
                    cv = sheet_vals[item.filename]
                    root = ET.fromstring(raw)
                    for c_el in root.iter(f"{{{ns}}}c"):
                        ref = c_el.attrib.get("r")
                        if ref in cv:
                            val = cv[ref]
                            old_v = c_el.find(f"{{{ns}}}v")
                            if old_v is not None:
                                c_el.remove(old_v)
                            v_el = ET.SubElement(c_el, f"{{{ns}}}v")
                            if isinstance(val, bool):
                                c_el.attrib["t"] = "b"
                                v_el.text = "1" if val else "0"
                            elif isinstance(val, (int, float)):
                                c_el.attrib.pop("t", None)
                                v_el.text = repr(float(val)) if isinstance(val, float) else str(val)
                            else:
                                c_el.attrib["t"] = "str"
                                v_el.text = str(val)
                    raw = ET.tostring(root, encoding="utf-8", xml_declaration=True)
                zout.writestr(item, raw)
        shutil.copyfile(tmp_out, xlsx_path)


def _styles():
    thin = Side(border_style="thin", color="CBD5E0")
    med = Side(border_style="medium", color="143642")
    return {
        "title": Font(name="Calibri", size=14, bold=True, color="143642"),
        "subtitle": Font(name="Calibri", size=10, italic=True, color="4A5568"),
        "sec": Font(name="Calibri", size=11, bold=True, color="143642"),
        "hdr_font": Font(name="Calibri", size=10, bold=True, color="FFFFFF"),
        "hdr_fill": PatternFill("solid", fgColor="143642"),
        "sub_fill": PatternFill("solid", fgColor="E6F0F2"),
        "funded_fill": PatternFill("solid", fgColor="E6F4EA"),
        "reserve_fill": PatternFill("solid", fgColor="FEF7E0"),
        "reject_fill": PatternFill("solid", fgColor="FCE8E6"),
        "tot_fill": PatternFill("solid", fgColor="EDF2F7"),
        "body": Font(name="Calibri", size=10, color="1A202C"),
        "bold": Font(name="Calibri", size=10, bold=True, color="1A202C"),
        "border": Border(left=thin, right=thin, top=thin, bottom=thin),
        "tot_border": Border(top=med, bottom=med, left=thin, right=thin),
    }


def _style_table(ws, r1, r2, c1, c2, st, num_fmts=None):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            if r == r1:
                cell.font = st["hdr_font"]
                cell.fill = st["hdr_fill"]
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = st["body"]
                cell.border = st["border"]
                if num_fmts and c in num_fmts:
                    cell.number_format = num_fmts[c]
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")


def _fit_cols(ws, min_w=12, max_w=34):
    for col in ws.columns:
        mx = 0
        for c in col:
            v = c.value
            if v is None:
                continue
            s = str(v)
            if s.startswith("="):
                mx = max(mx, 12)
            else:
                mx = max(mx, len(s))
        ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, min_w), max_w)


def _build_workbook(fig, out_path):
    wb = openpyxl.Workbook()
    st = _styles()
    ranked = fig["ranking"]  # 6 active strategies ordered #1..#6
    sdata = fig["strategies"]

    # ==================== TAB 1: Capital Allocation ====================
    ws1 = wb.active
    ws1.title = "Capital Allocation"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Pinheiros Electronic Trading S.A. | CY 2027 Systematic Equity Capital Allocation"
    ws1["A1"].font = st["title"]
    ws1["A2"] = (
        f"Recommendation: Fund {ranked[0]} (#1, BRL {sdata[ranked[0]]['net_return_2027_brl_m']:.2f}M) and "
        f"{ranked[1]} (#2, BRL {sdata[ranked[1]]['net_return_2027_brl_m']:.2f}M) at BRL 150M each; "
        f"designate {ranked[2]} (#3, BRL {sdata[ranked[2]]['net_return_2027_brl_m']:.2f}M) as Reserve."
    )
    ws1["A2"].font = st["bold"]
    ws1["A3"] = "Mandate Ref: PET-IC-2026-12 | Budget: BRL 300M (2 x BRL 150M Funded + 1 Reserve) | Inclusive Hurdle: BRL 13.50M (9.00%) | CY 2027 = 250 B3 Sessions"
    ws1["A3"].font = st["subtitle"]

    hdr1 = [
        "Rank", "Strategy Name", "Funding Status", "Allocated Capital (BRL M)",
        "Gross Alpha (BRL M)", "Adverse-Selection Drag (BRL M)",
        "Unfilled Opportunity Drag (BRL M)", "Annual Platform Fee (BRL M)",
        "Projected 2027 Net Return (BRL M)", "Net Return (%)",
        "Hurdle Margin (BRL M)", "Net Band Low (BRL M)", "Net Band High (BRL M)",
    ]
    ws1.append([])
    ws1.append(hdr1)  # row 5
    for idx, s in enumerate(ranked):
        r = 6 + idx
        # Row index on Tabs 2, 3, 4, 6 matches ranked order (rows 6..11)!
        ws1.cell(r, 1, f"=RANK(I{r},$I$6:$I$11)")
        ws1.cell(r, 2, s)
        ws1.cell(r, 3, f'=IF(I{r}<\'Mandate Terms & Data\'!$B$6,"Rejected",IF(A{r}<=2,"Funded",IF(A{r}=3,"Reserve","Rejected")))')
        ws1.cell(r, 4, f'=IF(C{r}="Funded",\'Mandate Terms & Data\'!$B$5,0)')
        ws1.cell(r, 5, f"='Signal Regime Alpha'!J{r}")
        ws1.cell(r, 6, f"='B3 Lending Adverse Sel'!G{r}")
        ws1.cell(r, 7, f"='Intraday Reservoir Replay'!L{r}")
        ws1.cell(r, 8, f"='Mandate Terms & Data'!E{r+7}")
        ws1.cell(r, 9, f"=E{r}-F{r}-G{r}-H{r}")
        ws1.cell(r, 10, f"=I{r}/'Mandate Terms & Data'!$B$5")
        ws1.cell(r, 11, f"=I{r}-'Mandate Terms & Data'!$B$6")
        ws1.cell(r, 12, sdata[s]["net_band"][0])
        ws1.cell(r, 13, sdata[s]["net_band"][1])

    _style_table(ws1, 5, 11, 1, 13, st, num_fmts={
        1: "0", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00",
        8: "#,##0.00", 9: "#,##0.00", 10: "0.00%", 11: "+#,##0.00;-#,##0.00;0.00",
        12: "#,##0.00", 13: "#,##0.00",
    })
    for idx, s in enumerate(ranked):
        r = 6 + idx
        fl = st["funded_fill"] if idx < 2 else (st["reserve_fill"] if idx == 2 else st["reject_fill"])
        ws1.cell(r, 3).fill = fl
        ws1.cell(r, 3).font = st["bold"]

    # Funded Portfolio Rollup (row 12)
    ws1.cell(12, 2, "Funded Sleeves Total (Top 2)")
    ws1.cell(12, 3, '=COUNTIF(C6:C11,"Funded")&" Funded"')
    for c_idx, col_l in [(4, "D"), (5, "E"), (6, "F"), (7, "G"), (8, "H"), (9, "I")]:
        ws1.cell(12, c_idx, f'=SUMIF($C$6:$C$11,"Funded",{col_l}6:{col_l}11)')
    ws1.cell(12, 10, "=I12/D12")
    ws1.cell(12, 11, "=I12-2*'Mandate Terms & Data'!$B$6")
    for c in range(1, 14):
        cell = ws1.cell(12, c)
        cell.font = st["bold"]
        cell.fill = st["tot_fill"]
        cell.border = st["tot_border"]
        if c in (4, 5, 6, 7, 8, 9):
            cell.number_format = "#,##0.00"
        elif c == 10:
            cell.number_format = "0.00%"
        elif c == 11:
            cell.number_format = "+#,##0.00;-#,##0.00;0.00"

    # Key governance control checks (rows 14-18)
    ws1["A14"] = "Committee Control Metrics"
    ws1["A14"].font = st["sec"]
    controls = [
        ("Budget Utilization (BRL M)", "=D12", "#,##0.00"),
        ("Funded #2 vs Reserve #3 Gap (BRL M)", "=I7-I8", "+#,##0.00;-#,##0.00;0.00"),
        ("Reserve #3 vs Rejected #4 Gap (BRL M)", "=I8-I9", "+#,##0.00;-#,##0.00;0.00"),
        ("Eligible Strategies Clearing BRL 13.50M Hurdle", '=COUNTIF(I6:I11,">="&\'Mandate Terms & Data\'!$B$6)', "0"),
        ("Cartesian Stability Flips (1,728 Defensible Variants)", fig["cartesian"]["flips_top2"], "0"),
    ]
    for i, (lbl, fml, nf) in enumerate(controls, 15):
        ws1.cell(i, 2, lbl).font = st["body"]
        val_c = ws1.cell(i, 4, fml)
        val_c.font = st["bold"]
        val_c.number_format = nf

    # Bar chart on Capital Allocation
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Projected CY 2027 Net Strategy Return (BRL Millions)"
    chart.y_axis.title = "BRL Millions"
    chart.x_axis.title = "Candidate Strategy"
    data_ref = Reference(ws1, min_col=9, min_row=5, max_row=11)
    cats_ref = Reference(ws1, min_col=2, min_row=6, max_row=11)
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 18
    chart.height = 10
    ws1.add_chart(chart, "F14")

    # ==================== TAB 2: Signal Regime Alpha ====================
    ws2 = wb.create_sheet("Signal Regime Alpha")
    ws2["A1"] = "Step 1: Informative-Observation Continuous-Time Regime Occupancy & 2027 Gross Alpha"
    ws2["A1"].font = st["title"]
    ws2["A2"] = "Killed-Generator CTMC MLE exp((Q - Gamma) dt) Gamma fitted across 10 sector pods per strategy (2023-2026); 250 B3 sessions on BRL 150M sleeve (scale = 3.75)."
    ws2["A2"].font = st["subtitle"]
    hdr2 = [
        "Strategy Name", "Audits (Clean)", "Raw BENIGN Share", "lambda (B->C)", "nu (C->B)",
        "True pi_BENIGN", "g_BENIGN (/day)", "g_CROWDED (/day)", "E[Daily Alpha] (bps)",
        "Projected 2027 Gross Alpha (BRL M)", "Row Mean Shortcut (BRL M)",
        "Naive CTMC Shortcut (BRL M)", "12-Variant Low (BRL M)", "12-Variant High (BRL M)",
    ]
    ws2.append([])
    ws2.append(hdr2)  # row 5
    for idx, s in enumerate(ranked):
        r = 6 + idx
        c = sdata[s]["ctmc"]
        ws2.cell(r, 1, s)
        ws2.cell(r, 2, c["n_obs"])
        ws2.cell(r, 3, c["raw_share_B"])
        ws2.cell(r, 4, c["lam"])
        ws2.cell(r, 5, c["nu"])
        ws2.cell(r, 6, f"=E{r}/(D{r}+E{r})")
        ws2.cell(r, 7, c["gB"])
        ws2.cell(r, 8, c["gC"])
        # Store exact muB and muC in columns P & Q for transparent formula audit!
        ws2.cell(r, 16, c["muB"])
        ws2.cell(r, 17, c["muC"])
        ws2.cell(r, 9, f"=F{r}*P{r}+(1-F{r})*Q{r}")
        ws2.cell(r, 10, f"=I{r}*'Mandate Terms & Data'!$B$7*'Mandate Terms & Data'!$B$5/10000")
        ws2.cell(r, 11, fig["step1"]["shortcuts"]["row_mean"][s])
        ws2.cell(r, 12, fig["step1"]["shortcuts"]["naive_ctmc_no_gamma"][s])
        ws2.cell(r, 13, sdata[s]["s1_band"][0])
        ws2.cell(r, 14, sdata[s]["s1_band"][1])
    ws2.cell(5, 16, "mu_BENIGN (bps/d)")
    ws2.cell(5, 17, "mu_CROWDED (bps/d)")
    _style_table(ws2, 5, 11, 1, 17, st, num_fmts={
        2: "#,##0", 3: "0.00%", 4: "0.0000", 5: "0.0000", 6: "0.00%", 7: "0.0000", 8: "0.0000",
        9: "0.000", 10: "#,##0.00", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00", 14: "#,##0.00",
        16: "0.000", 17: "0.000",
    })

    # ==================== TAB 3: B3 Lending Adverse Sel ====================
    ws3 = wb.create_sheet("B3 Lending Adverse Sel")
    ws3["A1"] = "Step 2: B3 BTC Securities-Lending Three-Way Parity Adverse-Selection Forecast"
    ws3["A1"].font = st["title"]
    ws3["A2"] = "Markout_5m_bps = alpha_s + gamma_rv*RV + gamma_abs*|slope| + beta_3way*(m_{k,t}*side*slope); valued at FY2026 BTC balances & 31 Dec 2026 forward strip (-110 bps, 22% RV)."
    ws3["A2"].font = st["subtitle"]
    hdr3 = [
        "Strategy Name", "Alpha_s (bps)", "Main-Effect Markout (bps)", "3-Way Parity Add-On (bps)",
        "Total Expected Markout (bps)", "2027 Planned Turnover (BRL M)",
        "Projected 2027 Adv-Sel Drag (BRL M)", "Main OLS Shortcut (BRL M)",
        "Raw-BTC GBDT Shortcut (BRL M)", "12-Variant Low (BRL M)", "12-Variant High (BRL M)",
    ]
    ws3.append([])
    ws3.append(hdr3)  # row 5
    c2 = fig["step2"]["coeffs"]
    # Store global Step 2 slopes in rows 14-16 for live formulas
    ws3["A13"] = "Fitted Global Step 2 Coefficients (32,000 Clean Fills across 500 B3 Tickers)"
    ws3["A13"].font = st["sec"]
    ws3["A14"], ws3["B14"] = "gamma_rv (bps / % RV)", c2["gamma_rv"]
    ws3["A15"], ws3["B15"] = "gamma_abs_slope (bps / |bps|)", c2["gamma_abs_slope"]
    ws3["A16"], ws3["B16"] = "beta_3way (bps / (m * side * slope))", c2["beta_3way"]
    ws3["A17"], ws3["B17"] = "Main-Effects OLS R-squared", fig["step2"]["r2_main_only"]
    ws3["A18"], ws3["B18"] = "Max |1-Way or 2-Way Residual Correlation|", max(abs(v) for k, v in fig["step2"]["marginal_corrs"].items() if k != "m_side_slope")
    ws3["A19"], ws3["B19"] = "3-Way Interaction Residual Correlation", fig["step2"]["marginal_corrs"]["m_side_slope"]
    for rr in range(14, 20):
        ws3.cell(rr, 1).font = st["body"]
        ws3.cell(rr, 2).font = st["bold"]
        ws3.cell(rr, 2).number_format = "0.0000"

    for idx, s in enumerate(ranked):
        r = 6 + idx
        tot_drag = fig["step2"]["golden"][s]
        turn = 3300.0
        tot_bps = tot_drag * 10000.0 / turn
        main_bps = c2["alphas"][s] + c2["gamma_rv"] * fig["implied_rv_20d_pct"] + c2["gamma_abs_slope"] * abs(fig["forward_di_curve_slope_bps"])
        addon_bps = tot_bps - main_bps
        ws3.cell(r, 1, s)
        ws3.cell(r, 2, c2["alphas"][s])
        ws3.cell(r, 3, f"=B{r}+$B$14*'Mandate Terms & Data'!$B$9+$B$15*ABS('Mandate Terms & Data'!$B$8)")
        ws3.cell(r, 4, round(addon_bps, 4))
        ws3.cell(r, 5, f"=C{r}+D{r}")
        ws3.cell(r, 6, f"='Mandate Terms & Data'!D{r+7}")
        ws3.cell(r, 7, f"=E{r}*F{r}/10000")
        ws3.cell(r, 8, fig["step2"]["shortcuts"]["main_ols_no_btc"][s])
        ws3.cell(r, 9, fig["step2"]["shortcuts"]["gbdt_raw_btc"][s])
        ws3.cell(r, 10, sdata[s]["s2_band"][0])
        ws3.cell(r, 11, sdata[s]["s2_band"][1])
    _style_table(ws3, 5, 11, 1, 11, st, num_fmts={
        2: "0.000", 3: "0.000", 4: "+0.000;-0.000;0.000", 5: "0.000", 6: "#,##0.0",
        7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00",
    })

    # ==================== TAB 4: Intraday Reservoir Replay ====================
    ws4 = wb.create_sheet("Intraday Reservoir Replay")
    ws4["A1"] = "Step 3: Intraday 8-Bar Resting-Book Liquidity Reservoir Replay (2027 Wave Schedules)"
    ws4["A1"].font = st["title"]
    ws4["A2"] = "Daily-reset reservoir R_{s,d,t} = min(R_max, max(0, R_{t-1} - F_{t-1}) + rho*V_t) replayed over 750 recorded B3 sessions (2024-2026) scaled to 250 CY 2027 sessions."
    ws4["A2"].font = st["subtitle"]
    hdr4 = [
        "Strategy Name", "R_max (BRL M)", "kappa (Open)", "rho (Refill)",
        "2027 Daily Notional (BRL M)", "Active Bars / Day", "Max Consecutive Bars",
        "Static Rate Shortcut (BRL M)", "Single-Bar GBDT (BRL M)", "1-Lag GBDT (BRL M)",
        "12-Variant High (BRL M)", "Projected 2027 Unfilled Drag (BRL M)", "12-Variant Low (BRL M)",
    ]
    ws4.append([])
    ws4.append(hdr4)  # row 5
    for idx, s in enumerate(ranked):
        r = 6 + idx
        rp = sdata[s]["reservoir"]
        wv = sdata[s]["wave_2027"]
        # Compute max consecutive non-zero bars
        mx_c, cur_c = 0, 0
        for x in wv:
            if x > 0:
                cur_c += 1; mx_c = max(mx_c, cur_c)
            else:
                cur_c = 0
        ws4.cell(r, 1, s)
        ws4.cell(r, 2, rp["R_max"])
        ws4.cell(r, 3, rp["kappa"])
        ws4.cell(r, 4, rp["rho"])
        ws4.cell(r, 5, round(sum(wv), 2))
        ws4.cell(r, 6, sum(1 for x in wv if x > 0))
        ws4.cell(r, 7, mx_c)
        ws4.cell(r, 8, fig["step3"]["shortcuts"]["static_rate_x_mean_drift"][s])
        ws4.cell(r, 9, fig["step3"]["shortcuts"]["single_bar_gbdt"][s])
        ws4.cell(r, 10, fig["step3"]["shortcuts"]["lag1_gbdt"][s])
        ws4.cell(r, 11, sdata[s]["s3_band"][1])
        ws4.cell(r, 12, fig["step3"]["golden"][s])
        ws4.cell(r, 13, sdata[s]["s3_band"][0])
    _style_table(ws4, 5, 11, 1, 13, st, num_fmts={
        2: "0.000", 3: "0.0000", 4: "0.0000", 5: "#,##0.00", 6: "0", 7: "0",
        8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00", 12: "#,##0.00", 13: "#,##0.00",
    })
    dc = fig["step3"]["drift_coeffs"]
    ws4["A13"] = "Pooled Excess-Demand Post-Bar Drift Parameters (36,000 Clean Bars)"
    ws4["A13"].font = st["sec"]
    ws4["A14"], ws4["B14"] = "Intercept d0 (bps)", dc["d0"]
    ws4["A15"], ws4["B15"] = "Intraday Volatility Slope d1 (bps / vol bps)", dc["d1_vol"]
    ws4["A16"], ws4["B16"] = "Excess-Demand Slope d2 (bps per U/V)", dc["d2_u_over_v"]
    for rr in range(14, 17):
        ws4.cell(rr, 1).font = st["body"]
        ws4.cell(rr, 2).font = st["bold"]
        ws4.cell(rr, 2).number_format = "0.0000"

    # ==================== TAB 5: Backtest & Robustness ====================
    ws5 = wb.create_sheet("Backtest & Robustness")
    ws5["A1"] = "Held-Out 2026 Validation (F1-F3) & 1,728-Variant Robustness Audit"
    ws5["A1"].font = st["title"]
    ws5.append([])
    ws5.append(["Diagnostic", "Held-Out 2026 Metric", "Structural Model", "Strongest Shortcut Rival", "Separation / Improvement"])
    f1, f2, f3 = fig["step1"]["f1"], fig["step2"]["f2"], fig["step3"]["f3"]
    ws5.append(["F1 (Signal Audits)", f"Joint (dt, S) NLL/obs ({f1['n_obs_2026']} transitions)", f1["nll_per_obs_killed"], f1["nll_per_obs_naive_ctmc"], f"+{f1['delta_ll_2026']:.1f} total LL"])
    ws5.append(["F2 (Adverse Selection)", "High-|slope| directional RMSE (bps)", f2["rmse_3way_bps"], f2["rmse_main_bps"], f"{f2['ratio']:.2f}x lower RMSE"])
    ws5.append(["F3 (Intraday Bursts)", f"4-bar burst-day cost RMSE ({f3['n_burst_days_2026']} days, BRL M)", f3["rmse_replay_brl_m"], f3["rmse_lag1_gbdt_brl_m"], f"{f3['ratio_vs_lag1_gbdt']:.2f}x vs 1-Lag GBDT"])
    _style_table(ws5, 3, 6, 1, 5, st, num_fmts={3: "0.0000", 4: "0.0000"})

    ws5["A9"] = "1,728 Cartesian Defensible Combinations (12 Step-1 x 12 Step-2 x 12 Step-3)"
    ws5["A9"].font = st["sec"]
    ws5.append(["Stability Check", "Result"])
    cart = fig["cartesian"]
    for lbl, val in [
        ("Total Cartesian Combinations Tested", cart["total"]),
        ("Top-2 Funded Set Flips", cart["flips_top2"]),
        ("#3 Reserve Strategy Flips", cart["flips_res3"]),
        ("BRL 13.50M Eligibility Set Flips", cart["flips_elig"]),
        ("Minimum #2 vs #3 Clearance (BRL M)", cart["min_gap_23_brl_m"]),
        ("Minimum #3 vs #4 Clearance (BRL M)", cart["min_gap_34_brl_m"]),
        ("Minimum #3 Margin Above BRL 13.50M Hurdle (BRL M)", cart["min_hurdle_3_brl_m"]),
        ("Maximum #4 Margin Relative to BRL 13.50M Hurdle (BRL M)", cart["max_hurdle_4_brl_m"]),
    ]:
        ws5.append([lbl, val])
    _style_table(ws5, 10, 18, 1, 2, st, num_fmts={2: "0.0000"})

    # ==================== TAB 6: Mandate Terms & Data ====================
    ws6 = wb.create_sheet("Mandate Terms & Data")
    ws6["A1"] = "Binding CY 2027 Mandate Parameters & Data Conformance Reconciliation"
    ws6["A1"].font = st["title"]
    ws6.append([])
    ws6.append(["Parameter", "Value", "Unit / Source"])
    params_6 = [
        ("Total 2027 Capital Budget", fig["budget_brl_m"], "BRL M (PET-IC-2026-12)"),
        ("Live Sleeve Capital (Each Funded Slot)", fig["sleeve_capital_brl_m"], "BRL M (Top 2 Funded)"),
        ("Inclusive Net Return Hurdle", fig["hurdle_brl_m"], "BRL M (9.00% on BRL 150M)"),
        ("CY 2027 B3 Trading Sessions", fig["trading_days_2027"], "Trading Days (B3 Calendar)"),
        ("31 Dec 2026 Forward DI1-Selic Slope", fig["forward_di_curve_slope_bps"], "bps (Forward_Market_Assumptions)"),
        ("2027 Implied 20d Realized Volatility", fig["implied_rv_20d_pct"], "% annualized (Forward_Market_Assumptions)"),
    ]
    for lbl, val, unit in params_6:
        ws6.append([lbl, val, unit])
    _style_table(ws6, 3, 9, 1, 3, st, num_fmts={2: "#,##0.00"})

    ws6["A11"] = "Active Proposal Contractual Terms (Ordered by 2027 Rank; Withdrawn Pilot Excluded)"
    ws6["A11"].font = st["sec"]
    ws6.append(["Proposal ID", "Strategy Name", "Sleeve Capital (BRL M)", "Planned Turnover (BRL M)", "Annual Platform Fee (BRL M)"])  # row 12
    for s in ranked:
        ws6.append([sdata[s]["proposal_id"], s, fig["sleeve_capital_brl_m"], 3300.0, sdata[s]["annual_platform_fee_brl_m"]])  # rows 13..18!
    _style_table(ws6, 12, 18, 1, 5, st, num_fmts={3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00"})

    hy = fig["data_hygiene"]
    ws6["A20"] = "Archive Deduplication & Conformance Control Log"
    ws6["A20"].font = st["sec"]
    ws6.append(["Archive", "Raw Rows", "Duplicates Removed", "Clean Rows", "Conformance Notes"])
    ws6.append(["strategy_signal_audit_log_2023_2026.csv", hy["raw_audits"], hy["dup_audits"], hy["clean_audits"], f"{hy['pct_unit_audits']} PCT_PER_DAY rows x 100; {hy['slash_audits']} DD/MM/YYYY dates"])
    ws6.append(["strategy_execution_fills_2023_2026.csv", hy["raw_fills"], hy["dup_fills"], hy["clean_fills"], f"{hy['slash_fills']} DD/MM/YYYY dates parsed"])
    ws6.append(["b3_btc_lending_balances_2023_2026.csv", hy["btc_rows"], 0, hy["btc_rows"], f"{hy['tickers']} tickers x {hy['macro_months']} months"])
    ws6.append(["intraday_order_book_bars_2024_2026.csv", hy["raw_bars"], hy["dup_bars"], hy["clean_bars"], f"{hy['slash_bars']} DD/MM/YYYY dates parsed"])
    _style_table(ws6, 21, 25, 1, 5, st, num_fmts={2: "#,##0", 3: "#,##0", 4: "#,##0"})

    for ws in wb.worksheets:
        _fit_cols(ws)
        ws.freeze_panes = "A6" if ws.title in ("Capital Allocation", "Signal Regime Alpha", "B3 Lending Adverse Sel", "Intraday Reservoir Replay") else "A4"

    wb.save(out_path)
    _recalc_with_calc(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Diogo Cardoso",
        last_by="Melissa Camargo",
        created="2026-12-31T14:20:00Z",
        modified="2026-12-31T14:35:00Z",
        title="Pinheiros Electronic Trading CY 2027 Strategy Capital Allocation Model",
        excel=True,
        company="Pinheiros Electronic Trading S.A.",
    )


def _write_csv_deliverable(fig, out_path):
    ranked = fig["ranking"]
    sdata = fig["strategies"]
    hdr = [
        "rank", "proposal_id", "strategy_name", "funding_status", "allocated_capital_brl_m",
        "gross_alpha_brl_m", "adverse_selection_drag_brl_m", "unfilled_opportunity_drag_brl_m",
        "annual_platform_fee_brl_m", "net_return_2027_brl_m", "net_return_pct",
        "hurdle_margin_brl_m", "net_band_low_brl_m", "net_band_high_brl_m",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for s in ranked:
            d = sdata[s]
            w.writerow([
                d["rank"], d["proposal_id"], s, d["funding_status"],
                f"{d['allocated_capital_brl_m']:.2f}",
                f"{d['gross_alpha_brl_m']:.2f}",
                f"{d['adverse_selection_drag_brl_m']:.2f}",
                f"{d['unfilled_opportunity_drag_brl_m']:.2f}",
                f"{d['annual_platform_fee_brl_m']:.2f}",
                f"{d['net_return_2027_brl_m']:.2f}",
                f"{d['net_return_pct']:.2f}",
                f"{d['hurdle_margin_brl_m']:.2f}",
                f"{d['net_band'][0]:.2f}",
                f"{d['net_band'][1]:.2f}",
            ])


def build_golden():
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    gdir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir, exist_ok=True)

    xlsx_path = os.path.join(gdir, "pinheiros_2027_strategy_allocation_model.xlsx")
    csv_path = os.path.join(gdir, "pinheiros_2027_strategy_funding_schedule.csv")
    _build_workbook(fig, xlsx_path)
    _write_csv_deliverable(fig, csv_path)

    # Distinct deterministic pre-as-of BRT timestamps
    stamps = {
        xlsx_path: dt.datetime(2026, 12, 31, 11, 35, 0, tzinfo=BRT),
        csv_path: dt.datetime(2026, 12, 31, 11, 38, 0, tzinfo=BRT),
    }
    for fp, tm in stamps.items():
        ts = tm.timestamp()
        os.utime(fp, (ts, ts))

    gzip_path = os.path.join(TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, gzip_path, prefix="", zone="America/Sao_Paulo")
    print(f"Built golden deliverables -> {gzip_path}")


if __name__ == "__main__":
    build_golden()
