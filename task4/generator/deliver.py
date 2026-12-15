#!/usr/bin/env python3
"""Build the two golden deliverables in task4/golden/ strictly from figures.json:
  1. rijnwaard_monitoring_rule_2027.json
  2. rijnwaard_statistical_calibration_2027.xlsx (6 domain-native tabs, live Excel formulas)

Normalized via postprocess.normalize_ooxml with distinct post-as-of timestamps (2027-01-02).
"""
import json
import os

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

import postprocess

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")

NAVY = "1B365D"
SLATE = "334E68"
PALE = "F0F4F8"
MINT = "E6F4EA"
ROSE = "FCE8E6"
BORDER_C = "C5CED8"


def _thin_border():
    s = Side(border_style="thin", color=BORDER_C)
    return Border(left=s, right=s, top=s, bottom=s)


def _style_title(ws, row, text, span_cols=7):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span_cols)
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = 22


def _style_banner_call(ws, row, text, span_cols=7):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span_cols)
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name="Calibri", size=10.5, bold=True, color="0B4F2A")
    c.fill = PatternFill("solid", fgColor=MINT)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 34


def _style_sec(ws, row, text, span_cols=7):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span_cols)
    c = ws.cell(row=row, column=1, value=text)
    c.font = Font(name="Calibri", size=11, bold=True, color=SLATE)
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[row].height = 19


def _style_hdr(ws, row, headers, fill_hex=NAVY):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bdr = _thin_border()
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr
    ws.row_dimensions[row].height = 22


def _style_rows(ws, start_row, end_row, n_cols, num_formats=None, bold_rows=()):
    bdr = _thin_border()
    pale_fill = PatternFill("solid", fgColor=PALE)
    for r in range(start_row, end_row + 1):
        is_bold = r in bold_rows
        for j in range(1, n_cols + 1):
            c = ws.cell(row=r, column=j)
            c.font = Font(name="Calibri", size=10, bold=is_bold, color="1A202C")
            c.border = bdr
            if (r - start_row) % 2 == 1 and not is_bold:
                c.fill = pale_fill
            if num_formats and j in num_formats:
                c.number_format = num_formats[j]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")


def _autofit(ws, min_w=12, max_w=46):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            if cell.row <= 2 and cell.column == 1:
                continue  # skip merged title banners
            val = "" if cell.value is None else str(cell.value)
            if val.startswith("="):
                best = max(best, 14)
            else:
                best = max(best, min(max_w, len(val) + 3))
        ws.column_dimensions[letter].width = best


def write_golden_json(fig):
    """1. rijnwaard_monitoring_rule_2027.json"""
    g = fig["graded"]
    rg = fig["rule_golden"]
    conf = fig["conformation"]
    rt = fig["routes"]
    payload = {
        "schema_version": "MRS-2027-CFG-1.0",
        "organization": fig["organization"],
        "engine": "RASE-4",
        "standard_reference": fig["standard"],
        "schedule_authority": "Ratified_Dec2026",
        "as_of_date": fig["as_of"],
        "rollout_effective_date": "2027-01-01",
        "decision_summary": fig["call_sentence"],
        "rule_profile": {
            "Gate_Cls": {
                "control_name": "Classifier Signal Gate",
                "committed_band": rg["bands"]["Gate_Cls"]["label"],
                "band_code": rg["bands"]["Gate_Cls"]["short"],
                "index_value": round(rg["values"]["Gate_Cls"], 4),
                "display_value": fig["display"]["gate_cls"],
                "thresholds": [1.55, 2.75],
            },
            "Gate_Nov": {
                "control_name": "Novel-Signature Quarantine Gate",
                "committed_band": rg["bands"]["Gate_Nov"]["label"],
                "band_code": rg["bands"]["Gate_Nov"]["short"],
                "index_value": round(rg["values"]["Gate_Nov"], 2),
                "display_value": fig["display"]["gate_nov"],
                "thresholds": [24000, 32000],
            },
            "Gate_Tail": {
                "control_name": "Dual-Channel Concurrency Gate",
                "committed_band": rg["bands"]["Gate_Tail"]["label"],
                "band_code": rg["bands"]["Gate_Tail"]["short"],
                "index_value": round(rg["values"]["Gate_Tail"], 4),
                "display_value": fig["display"]["gate_tail"],
                "thresholds": [9.5, 21.0],
            },
        },
        "systemic_dial": {
            "control_name": "Systemic Reserve Escalation Dial",
            "committed_dial": rg["bands"]["Dial_Sys"]["label"],
            "dial_code": rg["bands"]["Dial_Sys"]["short"],
            "i_sys_value": round(rg["values"]["Dial_Sys"], 4),
            "display_value": fig["display"]["dial_sys"],
            "thresholds": [5.10, 7.95],
            "formula": "Gate_Cls^0.70 * (Gate_Nov / 10000)^0.65 * (1 + Gate_Tail / 10)^0.75",
            "exponents": {"cls": 0.70, "nov": 0.65, "tail": 0.75},
        },
        "forecasts": {
            "beta_1": {
                "estimate": g["F1_beta1"]["display"],
                "unrounded": round(g["F1_beta1"]["value"], 6),
                "band": g["F1_beta1"]["band"],
                "unit": g["F1_beta1"]["unit"],
                "feature_code": "VEL_SIG_01",
            },
            "gamma": {
                "estimate": g["F1_gamma"]["display"],
                "unrounded": round(g["F1_gamma"]["value"], 6),
                "band": g["F1_gamma"]["band"],
                "unit": g["F1_gamma"]["unit"],
            },
            "U_2x": {
                "estimate": g["F2_u2"]["display"],
                "unrounded": round(g["F2_u2"]["value"], 2),
                "band": g["F2_u2"]["band"],
                "unit": g["F2_u2"]["unit"],
                "horizon_events": 60000,
            },
            "U_3x": {
                "estimate": g["F2_u3"]["display"],
                "unrounded": round(g["F2_u3"]["value"], 2),
                "band": g["F2_u3"]["band"],
                "unit": g["F2_u3"]["unit"],
                "horizon_events": 90000,
            },
            "eta": {
                "estimate": g["F3_eta"]["display"],
                "unrounded": round(g["F3_eta"]["value"], 6),
                "band": g["F3_eta"]["band"],
                "unit": g["F3_eta"]["unit"],
            },
            "E_dual": {
                "estimate": g["F3_e_dual"]["display"],
                "unrounded": round(g["F3_e_dual"]["value"], 4),
                "band": g["F3_e_dual"]["band"],
                "unit": g["F3_e_dual"]["unit"],
                "marginal_tail_level": 0.0002,
                "planned_windows_2027": 1000000,
            },
        },
        "rejected_profiles": [
            {
                "label": "CV-Ridge + Heaps Rarefaction + Student-t Copula",
                "profile": rt["rigorous_standard"]["profile_str"],
                "i_sys": round(rt["rigorous_standard"]["values"]["Dial_Sys"], 2),
                "reason": "Shrinks structural classifier parameters via L2 penalty, overshoots 3x unseen signatures under rarefaction power-law extrapolation, and forces asymptotic dependence chi > 0.",
            },
            {
                "label": "Unpenalized MLE + Linear Good-Turing + Gaussian Copula",
                "profile": rt["direct_raw"]["profile_str"],
                "i_sys": round(rt["direct_raw"]["values"]["Dial_Sys"], 2),
                "reason": "Suffers high-dimensional logistic MLE upward inflation at p/n = 0.170, ignores re-discovery overlap at t = 3.0, and severely understates dual-channel upper-tail dependence.",
            },
            {
                "label": "CV-Ridge + Chao-2009 + Gaussian Copula",
                "profile": rt["reflex"]["profile_str"],
                "i_sys": round(rt["reflex"]["values"]["Dial_Sys"], 2),
                "reason": "Under-provisions all three control gates and collapses systemic reserve dial to Dial-A.",
            },
        ],
        "conformation_audit": {
            "cohort_settled_rows": conf["cohort"]["settled_rows"],
            "cohort_predictors": conf["cohort"]["n_features"],
            "cohort_provisional_excluded": conf["cohort"]["provisional_excluded"],
            "cohort_duplicates_superseded": conf["cohort"]["duplicates_superseded"],
            "signature_settled_events": conf["signatures"]["settled_events"],
            "signature_distinct_observed": conf["signatures"]["s_obs"],
            "signature_shadow_excluded": conf["signatures"]["shadow_excluded"],
            "signature_legacy_remapped": conf["signatures"]["legacy_remapped"],
            "stress_windows_total": conf["stress"]["total_windows"],
            "stress_v1_scale_divisor": conf["stress"]["v1_scale_divisor"],
        },
    }
    out = os.path.join(GOLDEN_DIR, "rijnwaard_monitoring_rule_2027.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
    return out


def write_golden_xlsx(fig):
    """2. rijnwaard_statistical_calibration_2027.xlsx (6 domain-native tabs, live Excel formulas)"""
    wb = openpyxl.Workbook()
    g = fig["graded"]
    s1 = fig["step1"]
    s2 = fig["step2"]
    s3 = fig["step3"]
    conf = fig["conformation"]

    # ------------------------------------------------------------------
    # TAB 1: Rule Determination (opens on call, live formulas everywhere!)
    # ------------------------------------------------------------------
    ws = wb.active
    ws.title = "Rule Determination"
    ws.views.sheetView[0].showGridLines = True

    _style_title(ws, 1, "Stichting Rijnwaard Statistiek - RASE-4 2027 Monitoring Rule Determination (MRS-2027)", 7)
    _style_banner_call(ws, 2, fig["call_sentence"], 7)

    _style_sec(ws, 4, "1. Unrounded Population Forecasts (Linked from Component Calibration Tabs)", 7)
    _style_hdr(ws, 5, ["Component", "Parameter", "Unrounded Estimate", "Display Value", "Band Low", "Band High", "Unit"])
    comp_rows = [
        ["Classifier Signal", "beta_1 (VEL_SIG_01)", "='Classifier Signal AMP'!C7", "='Classifier Signal AMP'!C7", g["F1_beta1"]["band"][0], g["F1_beta1"]["band"][1], g["F1_beta1"]["unit"]],
        ["Classifier Signal", "gamma (||beta||_2)",  "='Classifier Signal AMP'!D7", "='Classifier Signal AMP'!D7", g["F1_gamma"]["band"][0], g["F1_gamma"]["band"][1], g["F1_gamma"]["unit"]],
        ["Signature Discovery", "U(2.0) (60,000 events)", "='Signature Discovery'!C7", "='Signature Discovery'!C7", g["F2_u2"]["band"][0], g["F2_u2"]["band"][1], g["F2_u2"]["unit"]],
        ["Signature Discovery", "U(3.0) (90,000 events)", "='Signature Discovery'!D7", "='Signature Discovery'!D7", g["F2_u3"]["band"][0], g["F2_u3"]["band"][1], g["F2_u3"]["unit"]],
        ["Dual-Channel Extremes", "eta (upper tail index)", "='Dual-Channel Extremes'!C7", "='Dual-Channel Extremes'!C7", g["F3_eta"]["band"][0], g["F3_eta"]["band"][1], g["F3_eta"]["unit"]],
        ["Dual-Channel Extremes", "E_dual (1-in-5,000 / 1M)", "='Dual-Channel Extremes'!D7", "='Dual-Channel Extremes'!D7", g["F3_e_dual"]["band"][0], g["F3_e_dual"]["band"][1], g["F3_e_dual"]["unit"]],
    ]
    for idx, r in enumerate(comp_rows, start=6):
        for j, val in enumerate(r, start=1):
            ws.cell(row=idx, column=j, value=val)
    _style_rows(ws, 6, 11, 7)
    for r, fmt in [(6, "0.000"), (7, "0.000"), (8, "#,##0"), (9, "#,##0"), (10, "0.000"), (11, "0.00")]:
        ws.cell(row=r, column=3).number_format = "0.0000" if r in (6, 7, 10, 11) else "#,##0.0"
        ws.cell(row=r, column=4).number_format = fmt
        ws.cell(row=r, column=5).number_format = fmt
        ws.cell(row=r, column=6).number_format = fmt

    _style_sec(ws, 13, "2. MRS-2027 Control Gate Evaluation and Non-Additive Systemic Dial (Ratified_Dec2026)", 7)
    _style_hdr(ws, 14, ["Control", "Formula Basis", "Computed Index", "Band-1 Upper (<)", "Band-2 Upper (<)", "Committed Classification", "Margin to Nearest Edge"])
    # Live Excel formulas referencing C6:C11 directly!
    gate_rows = [
        ["Gate_Cls",  "beta_1 * gamma", "=C6*C7", 1.55, 2.75,
         '=IF(C15<D15,"Band-1 (Standard)",IF(C15<E15,"Band-2 (Elevated)","Band-3 (Maximum)"))',
         "=MIN(ABS(C15-D15),ABS(E15-C15))"],
        ["Gate_Nov",  "U(3.0)", "=C9", 24000, 32000,
         '=IF(C16<D16,"Band-1 (Routine)",IF(C16<E16,"Band-2 (Expanded)","Band-3 (Surge-Quarantine)"))',
         "=MIN(ABS(C16-D16),ABS(E16-C16))"],
        ["Gate_Tail", "E_dual", "=C11", 9.5, 21.0,
         '=IF(C17<D17,"Band-1 (Passive)",IF(C17<E17,"Band-2 (Active-Breaker)","Band-3 (Hard-Lockout)"))',
         "=MIN(ABS(C17-D17),ABS(E17-C17))"],
        ["Dial_Sys",  "Gate_Cls^0.70 * (Gate_Nov/10000)^0.65 * (1+Gate_Tail/10)^0.75",
         "=(C15^0.70)*((C16/10000)^0.65)*((1+C17/10)^0.75)", 5.10, 7.95,
         '=IF(C18<D18,"Dial-A (Baseline)",IF(C18<E18,"Dial-B (Elevated Monitoring)","Dial-C (Full Escalation)"))',
         "=MIN(ABS(C18-D18),ABS(E18-C18))"],
    ]
    for idx, r in enumerate(gate_rows, start=15):
        for j, val in enumerate(r, start=1):
            ws.cell(row=idx, column=j, value=val)
    _style_rows(ws, 15, 18, 7, bold_rows=(18,))
    for r, fmt in [(15, "0.00"), (16, "#,##0"), (17, "0.00"), (18, "0.00")]:
        ws.cell(row=r, column=3).number_format = fmt
        ws.cell(row=r, column=4).number_format = fmt
        ws.cell(row=r, column=5).number_format = fmt
        ws.cell(row=r, column=7).number_format = fmt
    for r in range(15, 19):
        ws.cell(row=r, column=6).fill = PatternFill("solid", fgColor=MINT)
        ws.cell(row=r, column=6).font = Font(name="Calibri", size=10, bold=True, color="0B4F2A")

    ws.freeze_panes = "A6"
    _autofit(ws)

    # ------------------------------------------------------------------
    # TAB 2: Classifier Signal AMP (Step 1)
    # ------------------------------------------------------------------
    ws1 = wb.create_sheet("Classifier Signal AMP")
    _style_title(ws1, 1, "Classifier Structural Signal Calibration (benchmark_cohort_2026.csv, n=3,200, p=544)", 7)
    _style_sec(ws1, 3, "Cohort Conformation Audit: 3,680 raw -> 280 PROVISIONAL_BENCH excluded, 200 older duplicates superseded -> 3,200 settled labelled rows (kappa = 0.170)", 7)

    _style_sec(ws1, 5, "1. AMP Debiased Estimates Across Penalty Sweep (Invariance Diagnostic)", 7)
    _style_hdr(ws1, 6, ["Estimator Specification", "L2 Penalty", "Debiased beta_1", "Debiased gamma", "AMP alpha*", "Raw ||beta_hat||_2", "Gate_Cls = beta_1*gamma"])
    s1_rows = [
        ("Sur-Candes MLE-AMP (Primary)", 0.0, s1["golden"]["beta1"], s1["golden"]["gamma"], s1["golden"]["alpha"], s1["golden"]["raw_norm"]),
        ("Salehi Ridge-AMP (L2=25)",     25.0, s1["variants"]["amp_l2_25"]["beta1"], s1["variants"]["amp_l2_25"]["gamma"], s1["variants"]["amp_l2_25"]["alpha"], s1["variants"]["amp_l2_25"]["raw_norm"]),
        ("Salehi Ridge-AMP (L2=50)",     50.0, s1["variants"]["amp_l2_50"]["beta1"], s1["variants"]["amp_l2_50"]["gamma"], s1["variants"]["amp_l2_50"]["alpha"], s1["variants"]["amp_l2_50"]["raw_norm"]),
        ("Salehi Ridge-AMP (L2=80)",     80.0, s1["variants"]["amp_l2_80"]["beta1"], s1["variants"]["amp_l2_80"]["gamma"], s1["variants"]["amp_l2_80"]["alpha"], s1["variants"]["amp_l2_80"]["raw_norm"]),
        ("Salehi Ridge-AMP (L2=120)",   120.0, s1["variants"]["amp_l2_120"]["beta1"], s1["variants"]["amp_l2_120"]["gamma"], s1["variants"]["amp_l2_120"]["alpha"], s1["variants"]["amp_l2_120"]["raw_norm"]),
        ("Salehi Ridge-AMP (L2=180)",   180.0, s1["variants"]["amp_l2_180"]["beta1"], s1["variants"]["amp_l2_180"]["gamma"], s1["variants"]["amp_l2_180"]["alpha"], s1["variants"]["amp_l2_180"]["raw_norm"]),
        ("Subsample AMP (n=3,040, L2=50)", 50.0, s1["variants"]["amp_sub3040_l2_50"]["beta1"], s1["variants"]["amp_sub3040_l2_50"]["gamma"], s1["variants"]["amp_sub3040_l2_50"]["alpha"], s1["variants"]["amp_sub3040_l2_50"]["raw_norm"]),
        ("Col-Standardized MLE-AMP",      0.0, s1["variants"]["amp_colstd_mle"]["beta1"], s1["variants"]["amp_colstd_mle"]["gamma"], s1["variants"]["amp_colstd_mle"]["alpha"], s1["variants"]["amp_colstd_mle"]["raw_norm"]),
    ]
    for idx, (nm, l2v, b1v, gv, av, rnv) in enumerate(s1_rows, start=7):
        ws1.cell(row=idx, column=1, value=nm)
        ws1.cell(row=idx, column=2, value=l2v)
        ws1.cell(row=idx, column=3, value=b1v)
        ws1.cell(row=idx, column=4, value=gv)
        ws1.cell(row=idx, column=5, value=av)
        ws1.cell(row=idx, column=6, value=rnv)
        ws1.cell(row=idx, column=7, value=f"=C{idx}*D{idx}")
    _style_rows(ws1, 7, 14, 7, {2: "0.0", 3: "0.000", 4: "0.000", 5: "0.000", 6: "0.000", 7: "0.00"}, bold_rows=(7,))

    _style_sec(ws1, 16, "2. Standard Unadjusted Estimators and 5-Fold Cross-Validation Profile", 7)
    _style_hdr(ws1, 17, ["Alternative Method", "beta_1", "gamma", "Gate_Cls", "5-Fold CV Log-Loss", "CV Cal Slope", "Gate_Cls Band"])
    cv_t = s1["rivals"]["cv_table"]
    best_l2 = s1["rivals"]["best_l2"]
    r1_rows = [
        ("Unpenalized Logistic MLE (raw)", s1["rivals"]["mle"]["beta1"], s1["rivals"]["mle"]["gamma"], cv_t["0.0"]["ll"] if "0.0" in cv_t else cv_t[0.0]["ll"], cv_t["0.0"]["cal_slope"] if "0.0" in cv_t else cv_t[0.0]["cal_slope"]),
        (f"5-Fold CV-Winning Ridge (L2={best_l2:.0f})", s1["rivals"]["ridge_cv"]["beta1"], s1["rivals"]["ridge_cv"]["gamma"], cv_t[str(best_l2)]["ll"] if str(best_l2) in cv_t else cv_t[best_l2]["ll"], cv_t[str(best_l2)]["cal_slope"] if str(best_l2) in cv_t else cv_t[best_l2]["cal_slope"]),
        ("Hybrid (unpenalized VEL_SIG_01 + Ridge)", s1["rivals"]["hybrid"]["beta1"], s1["rivals"]["hybrid"]["gamma"], None, None),
        ("Platt-Rescaled MLE", s1["rivals"]["platt"]["beta1"], s1["rivals"]["platt"]["gamma"], None, None),
        ("Univariate Logit on VEL_SIG_01", s1["rivals"]["univariate"]["beta1"], s1["rivals"]["univariate"]["gamma"], None, None),
        ("Top-20 Univariate Screened Logit", s1["rivals"]["cutoff_top20"]["beta1"], s1["rivals"]["cutoff_top20"]["gamma"], None, None),
    ]
    for idx, (nm, b1v, gv, cvll, cvcs) in enumerate(r1_rows, start=18):
        ws1.cell(row=idx, column=1, value=nm)
        ws1.cell(row=idx, column=2, value=b1v)
        ws1.cell(row=idx, column=3, value=gv)
        ws1.cell(row=idx, column=4, value=f"=B{idx}*C{idx}")
        ws1.cell(row=idx, column=5, value=cvll if cvll is not None else "-")
        ws1.cell(row=idx, column=6, value=cvcs if cvcs is not None else "-")
        ws1.cell(row=idx, column=7, value=f'=IF(D{idx}<1.55,"Band-1",IF(D{idx}<2.75,"Band-2","Band-3"))')
    _style_rows(ws1, 18, 23, 7, {2: "0.000", 3: "0.000", 4: "0.00", 5: "0.0000", 6: "0.000"})
    ws1.freeze_panes = "A7"
    _autofit(ws1)

    # ------------------------------------------------------------------
    # TAB 3: Signature Discovery (Step 2)
    # ------------------------------------------------------------------
    ws2 = wb.create_sheet("Signature Discovery")
    _style_title(ws2, 1, "Multi-Horizon Unseen Anomaly-Signature Discovery (signature_event_log_2026.csv, n=30,000)", 6)
    _style_sec(ws2, 3, f"Conformation: 30,800 raw -> 800 REPLAY_SHADOW excluded, {conf['signatures']['legacy_remapped']:,} legacy codes remapped -> 30,000 settled events, S_obs = {conf['signatures']['s_obs']:,}", 6)

    _style_sec(ws2, 5, "1. Nonparametric Discovery Estimators vs Standard Parametric & Rarefaction Rivals", 6)
    _style_hdr(ws2, 6, ["Estimator", "Category", "U(2.0) (60,000 events)", "U(3.0) (90,000 events)", "50/50 Split Pred (Act 7,063)", "Gate_Nov Band"])
    bt = s2["rivals"]["backtest_50_50"]
    s2_rows = [
        ("Kiefer-Wolfowitz Poisson NPMLE (Primary, KKT-converged)", "Golden Family", s2["golden"]["u2"], s2["golden"]["u3"], bt["kw"]),
        ("Efron-Thisted Weighted NNLS (k=18)",       "Golden Family", s2["variants"]["et_nnls_k18"]["u2"], s2["variants"]["et_nnls_k18"]["u3"], None),
        ("Orlitsky-Suresh-Wu Binomial SGT (k+2)",    "Golden Family", s2["variants"]["osw_bin_k2"]["u2"], s2["variants"]["osw_bin_k2"]["u3"], bt["sgt"]),
        ("Orlitsky-Suresh-Wu Poisson SGT (Thm 1)",   "Golden Family", s2["osw_thm1"]["u2"], s2["osw_thm1"]["u3"], None),
        ("Heaps Power Law on Rarefaction (R^2=0.9993)", "Rival (High)", s2["rivals"]["heaps"]["u2"], s2["rivals"]["heaps"]["u3"], bt["heaps"]),
        ("Chao-2009 Finite-Horizon Extrapolation",   "Rival (Low)",  s2["rivals"]["chao2009"]["u2"], s2["rivals"]["chao2009"]["u3"], bt["chao"]),
        ("Gamma-Poisson Zero-Truncated NegBin (all-k MLE)", "Rival (Low)", s2["rivals"]["ztnb"]["u2"], s2["rivals"]["ztnb"]["u3"], None),
        ("Linear Good-Turing (t * f_1)",             "Rival (High)", s2["rivals"]["lin_gt"]["u2"], s2["rivals"]["lin_gt"]["u3"], None),
        ("Raw Alternating Good-Toulmin (k=10)",      "Rival (Divergent)", s2["rivals"]["raw_gt"]["u2"], s2["rivals"]["raw_gt"]["u3"], None),
    ]
    for idx, (nm, cat, u2v, u3v, btv) in enumerate(s2_rows, start=7):
        ws2.cell(row=idx, column=1, value=nm)
        ws2.cell(row=idx, column=2, value=cat)
        ws2.cell(row=idx, column=3, value=u2v)
        ws2.cell(row=idx, column=4, value=u3v)
        ws2.cell(row=idx, column=5, value=btv if btv is not None else "-")
        ws2.cell(row=idx, column=6, value=f'=IF(D{idx}<24000,"Band-1",IF(D{idx}<32000,"Band-2","Band-3"))')
    _style_rows(ws2, 7, 15, 6, {3: "#,##0", 4: "#,##0", 5: "#,##0"}, bold_rows=(7,))

    _style_sec(ws2, 17, "2. Observed Frequency-of-Frequencies Spectrum (phi_1 through phi_10)", 6)
    _style_hdr(ws2, 18, ["Occurrence Count k", "Distinct Signatures phi_k", "Events Accounted (k * phi_k)", "Share of S_obs", "Share of 30,000 Events", "Notes"])
    for k_i, phi_v in enumerate(conf["phi_1_to_10"], start=1):
        r = 18 + k_i
        ws2.cell(row=r, column=1, value=k_i)
        ws2.cell(row=r, column=2, value=phi_v)
        ws2.cell(row=r, column=3, value=f"=A{r}*B{r}")
        ws2.cell(row=r, column=4, value=f"=B{r}/{conf['signatures']['s_obs']}")
        ws2.cell(row=r, column=5, value=f"=C{r}/{conf['signatures']['settled_events']}")
        ws2.cell(row=r, column=6, value="Singletons (rare tail)" if k_i == 1 else ("Doubletons (medium+rare mix)" if k_i == 2 else "Higher-order spectrum"))
    _style_rows(ws2, 19, 28, 6, {1: "0", 2: "#,##0", 3: "#,##0", 4: "0.00%", 5: "0.00%"})
    ws2.freeze_panes = "A7"
    _autofit(ws2)

    # ------------------------------------------------------------------
    # TAB 4: Dual-Channel Extremes (Step 3)
    # ------------------------------------------------------------------
    ws3 = wb.create_sheet("Dual-Channel Extremes")
    _style_title(ws3, 1, "Dual-Channel Simultaneous Extreme Breach Calibration (60,000 Windows, p*=0.0002)", 6)
    _style_sec(ws3, 3, "Conformation: 30,000 stress_2025_v1 windows divided by 100.0 + 30,000 stress_2026_v2 native windows = 60,000 windows; M_2027 = 1,000,000", 6)

    _style_sec(ws3, 5, "1. Ledford-Tawn Upper-Tail Estimates vs Full-Sample Parametric Copulas & GMM", 6)
    _style_hdr(ws3, 6, ["Specification", "Category", "Tail Index eta", "E_dual (per 1M win)", "Full-Sample Copula LL", "Gate_Tail Band"])
    s3_rows = [
        ("Ledford-Tawn Frechet-Hill (q=0.975, Primary)", "Golden Family", s3["golden"]["eta"], s3["golden"]["e_dual"], None),
        ("Ledford-Tawn Frechet-Hill (q=0.960)",          "Golden Family", s3["variants"]["lt_frechet_hill_960"]["eta"], s3["variants"]["lt_frechet_hill_960"]["e_dual"], None),
        ("Ledford-Tawn Frechet-Hill (q=0.985)",          "Golden Family", s3["variants"]["lt_frechet_hill_985"]["eta"], s3["variants"]["lt_frechet_hill_985"]["e_dual"], None),
        ("Ledford-Tawn Pareto-Hill (q=0.985)",           "Golden Family", s3["variants"]["lt_pareto_hill_985"]["eta"], s3["variants"]["lt_pareto_hill_985"]["e_dual"], None),
        ("Ledford-Tawn Frechet Log-OLS (q=0.975)",       "Golden Family", s3["variants"]["lt_frechet_ols_975"]["eta"], s3["variants"]["lt_frechet_ols_975"]["e_dual"], None),
        ("Student-t Copula MLE (nu>=2, AIC Winner)",     "Rival (High)",  s3["rivals"]["student_t"]["eta"], s3["rivals"]["student_t"]["e_dual"], s3["rivals"]["ll_t"]),
        ("Gumbel Copula (Kendall tau inversion)",        "Rival (High)",  s3["rivals"]["gumbel"]["eta"], s3["rivals"]["gumbel"]["e_dual"], None),
        ("Gaussian Copula (rho = 0.469)",                "Rival (Low)",   s3["rivals"]["gaussian"]["eta"], s3["rivals"]["gaussian"]["e_dual"], s3["rivals"]["ll_gauss"]),
        ("Survival-Gumbel Copula (Kendall tau)",         "Rival (Low)",   s3["rivals"]["surv_gumbel"]["eta"], s3["rivals"]["surv_gumbel"]["e_dual"], None),
        ("BIC-Selected GMM (K=3 on Normal Scores)",      "Rival (Low)",   s3["rivals"]["gmm3_bic"]["eta"], s3["rivals"]["gmm3_bic"]["e_dual"], None),
    ]
    for idx, (nm, cat, etv, edv, llv) in enumerate(s3_rows, start=7):
        ws3.cell(row=idx, column=1, value=nm)
        ws3.cell(row=idx, column=2, value=cat)
        ws3.cell(row=idx, column=3, value=etv)
        ws3.cell(row=idx, column=4, value=edv)
        ws3.cell(row=idx, column=5, value=llv if llv is not None else "-")
        ws3.cell(row=idx, column=6, value=f'=IF(D{idx}<9.5,"Band-1",IF(D{idx}<21.0,"Band-2","Band-3"))')
    _style_rows(ws3, 7, 16, 6, {3: "0.000", 4: "0.00", 5: "#,##0.0"}, bold_rows=(7,))

    _style_sec(ws3, 18, "2. Empirical Upper-Tail Dependence Decay chi(u) = P(U>u, V>u)/(1-u)", 6)
    _style_hdr(ws3, 19, ["Quantile u", "1 - u", "Empirical chi(u)", "Implied Joint Exceedance", "Interpretation", "Refutes"])
    chi_c = s3["rivals"]["chi_curve"]
    for idx, u_k in enumerate(["0.9", "0.95", "0.98", "0.99", "0.995"], start=20):
        u_num = float(u_k)
        c_val = chi_c[u_k] if u_k in chi_c else chi_c[u_num]
        ws3.cell(row=idx, column=1, value=u_num)
        ws3.cell(row=idx, column=2, value=1.0 - u_num)
        ws3.cell(row=idx, column=3, value=c_val)
        ws3.cell(row=idx, column=4, value=f"=B{idx}*C{idx}")
        ws3.cell(row=idx, column=5, value="Monotone decay toward 0 (chi = 0, eta ~ 0.80)")
        ws3.cell(row=idx, column=6, value="Student-t / Gumbel constant chi > 0")
    _style_rows(ws3, 20, 24, 6, {1: "0.000", 2: "0.000", 3: "0.0000", 4: "0.00000"})
    ws3.freeze_panes = "A7"
    _autofit(ws3)

    # ------------------------------------------------------------------
    # TAB 5: Alternative Methods (clean valid routes + tempting wrong workflows)
    # ------------------------------------------------------------------
    ws4 = wb.create_sheet("Alternative Methods")
    _style_title(ws4, 1, "Comparison of Valid Alternative Specifications and Rejected Workflows", 7)
    _style_hdr(ws4, 3, ["Workflow / Route", "Gate_Cls", "Gate_Nov", "Gate_Tail", "Computed I_sys", "Resulting Dial", "Status"])
    rt = fig["routes"]
    alt_rows = [
        ("Committed Golden (MLE-AMP + KW NPMLE + LT Frechet-Hill)", rt["golden"]["values"]["Gate_Cls"], rt["golden"]["values"]["Gate_Nov"], rt["golden"]["values"]["Gate_Tail"], "Committed"),
        ("Valid Alt 1: Ridge-AMP (L2=50) + OSW Bin-SGT (k+2) + LT Frechet (q=0.985)",
         s1["variants"]["amp_l2_50"]["beta1"] * s1["variants"]["amp_l2_50"]["gamma"],
         s2["variants"]["osw_bin_k2"]["u3"], s3["variants"]["lt_frechet_hill_985"]["e_dual"], "Valid (Same Call)"),
        ("Valid Alt 2: Ridge-AMP (L2=120) + Efron-Thisted NNLS + LT Pareto-Hill",
         s1["variants"]["amp_l2_120"]["beta1"] * s1["variants"]["amp_l2_120"]["gamma"],
         s2["variants"]["et_nnls_k18"]["u3"], s3["variants"]["lt_pareto_hill_985"]["e_dual"], "Valid (Same Call)"),
        ("Valid Alt 3: Col-Std MLE-AMP + OSW Poisson SGT (Thm 1) + LT Log-OLS",
         s1["variants"]["amp_colstd_mle"]["beta1"] * s1["variants"]["amp_colstd_mle"]["gamma"],
         s2["osw_thm1"]["u3"], s3["variants"]["lt_frechet_ols_975"]["e_dual"], "Valid (Same Call)"),
        ("Rejected: CV-Winning Ridge + Heaps Rarefaction + AIC Student-t Copula",
         rt["rigorous_standard"]["values"]["Gate_Cls"], rt["rigorous_standard"]["values"]["Gate_Nov"], rt["rigorous_standard"]["values"]["Gate_Tail"], "Rejected (Fails Diagnostics)"),
        ("Rejected: Unpenalized MLE + Linear Good-Turing + Gaussian Copula",
         rt["direct_raw"]["values"]["Gate_Cls"], rt["direct_raw"]["values"]["Gate_Nov"], rt["direct_raw"]["values"]["Gate_Tail"], "Rejected (Fails Diagnostics)"),
        ("Rejected: CV-Ridge + Chao-2009 + Gaussian Copula",
         rt["reflex"]["values"]["Gate_Cls"], rt["reflex"]["values"]["Gate_Nov"], rt["reflex"]["values"]["Gate_Tail"], "Rejected (Fails Diagnostics)"),
        ("Rejected: Hybrid Unp-X1 Ridge + Chao-2009 + BIC GMM(K=3)",
         s1["rivals"]["hybrid"]["beta1"] * s1["rivals"]["hybrid"]["gamma"],
         s2["rivals"]["chao2009"]["u3"], s3["rivals"]["gmm3_bic"]["e_dual"], "Rejected (Fails Diagnostics)"),
    ]
    for idx, (nm, gc, gn, gt, st) in enumerate(alt_rows, start=4):
        ws4.cell(row=idx, column=1, value=nm)
        ws4.cell(row=idx, column=2, value=gc)
        ws4.cell(row=idx, column=3, value=gn)
        ws4.cell(row=idx, column=4, value=gt)
        ws4.cell(row=idx, column=5, value=f"=(B{idx}^0.70)*((C{idx}/10000)^0.65)*((1+D{idx}/10)^0.75)")
        ws4.cell(row=idx, column=6, value=f'=IF(E{idx}<5.10,"Dial-A",IF(E{idx}<7.95,"Dial-B","Dial-C"))')
        ws4.cell(row=idx, column=7, value=st)
    _style_rows(ws4, 4, 11, 7, {2: "0.00", 3: "#,##0", 4: "0.00", 5: "0.00"}, bold_rows=(4,))
    ws4.freeze_panes = "A4"
    _autofit(ws4)

    # ------------------------------------------------------------------
    # TAB 6: Definitions & Scope (authentic analyst audit sheet)
    # ------------------------------------------------------------------
    ws5 = wb.create_sheet("Definitions & Scope")
    _style_title(ws5, 1, "MRS-2027 Governance Conventions, Exclusions, and Source Register", 4)
    _style_hdr(ws5, 3, ["Topic", "Authority Source", "Pinned Convention / Scope", "Treatment in Calibration"])
    def_rows = [
        ("Valuation Date", "MRS-2027 §1.2", "31 December 2026 UTC; rollout effective 1 January 2027", "Strict archive cutoff applied"),
        ("Schedule Authority", "MRS-2027 §1.3 & Dec-2026 Email", "Ratified_Dec2026 supersedes Provisional_Q2_2026", "Provisional_Q2_2026 excluded"),
        ("Benchmark Cohort", "MRS-2027 §2.1 & Release Notes", "SETTLED_LABELLED only; latest extracted_utc per eval_id", "3,200 settled rows x 544 features"),
        ("Signature Log", "MRS-2027 §2.2 & Crosswalk TSV", "PRODUCTION only; LEG4-XXXXX mapped to canonical RW-XXXXXX", "30,000 events, 16,820 distinct codes"),
        ("Stress Telemetry", "MRS-2027 §2.3 & schema_audit_log", "Divide stress_2025_v1 bp100 readings by 100.0 before pooling", "60,000 native paired windows"),
        ("2025 Review PDF", "rase4_retrospective_review_2025.pdf", "Historical FY2025 context only (non-binding)", "Excluded from 2027 parameter fits"),
        ("Non-Scoped Extracts", "MRS-2027 §1.2", "clearing_latency_sla_2026.csv & participant_fee_tiers_2026.xlsx", "Excluded; zero effect on calibration"),
        ("Rounding & Tie-Break", "MRS-2027 §4.1-4.2", "Unrounded intermediates into I_sys; inclusive >= steps up band", "Live Excel formulas use unrounded links"),
    ]
    for idx, row in enumerate(def_rows, start=4):
        for j, v in enumerate(row, start=1):
            ws5.cell(row=idx, column=j, value=v)
    _style_rows(ws5, 4, 11, 4)
    ws5.freeze_panes = "A4"
    _autofit(ws5, max_w=54)

    out = os.path.join(GOLDEN_DIR, "rijnwaard_statistical_calibration_2027.xlsx")
    wb.save(out)
    postprocess.normalize_ooxml(
        out, excel=True,
        creator="Tobias Hoekstra",
        last_by="Tobias Hoekstra",
        created="2027-01-02T09:14:20Z",
        modified="2027-01-02T09:22:15Z",
        title="RASE-4 2027 Monitoring Rule Statistical Calibration Workbook",
        company="Stichting Rijnwaard Statistiek",
    )
    return out


def build_deliverables():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    fig = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    p_json = write_golden_json(fig)
    p_xlsx = write_golden_xlsx(fig)
    print(f"deliver.py: wrote {os.path.basename(p_json)} and {os.path.basename(p_xlsx)} to {GOLDEN_DIR}")
    return [p_json, p_xlsx]


if __name__ == "__main__":
    build_deliverables()
