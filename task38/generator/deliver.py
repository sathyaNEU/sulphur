#!/usr/bin/env python3
"""task38/generator/deliver.py: Build the three requested golden deliverables under task38/golden/
strictly from generator/figures.json, polished for golden-realism and scrubbed through
postprocess.py (normalize_ooxml, normalize_pptx, own_mtimes; chart PNG written with Software=None).

Deliverables:
  1. kattegat_aml_triage_2027.csv
  2. kattegat_aml_supervisory_2027.xlsx
  3. kattegat_aml_briefing_2027.pptx
"""
import csv
import io
import json
import os
import shutil
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402
import world as WD  # noqa: E402

GF = WD.GOLDEN_FILES
HUBS = WD.HUBS


def _load_figures():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_csv(golden_dir, fig):
    path = os.path.join(golden_dir, GF["csv"])
    fields = [
        "hub_code", "hub_name", "cleared_vol_2027_dkk_bn",
        "ch1_structuring_bps", "ch2_app_fraud_bps", "ch3_pkyc_mule_bps",
        "total_unmitigated_illicit_bps", "rank_2027", "examination_designation",
    ]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for row in fig["hub_table"]:
            w.writerow({
                "hub_code": row["hub_code"],
                "hub_name": row["hub_name"],
                "cleared_vol_2027_dkk_bn": f"{row['cleared_vol_2027_dkk_bn']:.2f}",
                "ch1_structuring_bps": f"{row['ch1_structuring_bps']:.2f}",
                "ch2_app_fraud_bps": f"{row['ch2_app_fraud_bps']:.2f}",
                "ch3_pkyc_mule_bps": f"{row['ch3_pkyc_mule_bps']:.2f}",
                "total_unmitigated_illicit_bps": f"{row['total_unmitigated_illicit_bps']:.2f}",
                "rank_2027": row["rank_2027"],
                "examination_designation": row["examination_designation"],
            })
    return path


def _write_xlsx(golden_dir, fig):
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="E8EEF5")
    exam_fill = PatternFill("solid", fgColor="FDEBD0")
    zebra = PatternFill("solid", fgColor="F7F9FB")
    call_fill = PatternFill("solid", fgColor="EEF4FA")

    f_title = Font(name="Calibri", size=13, bold=True, color="1B365D")
    f_call = Font(name="Calibri", size=10.5, bold=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111111")
    f_bold = Font(name="Calibri", size=10, bold=True, color="111111")
    f_note = Font(name="Calibri", size=9, italic=True, color="444444")

    thin = Side(style="thin", color="C5CFD9")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _style_table(ws, start_row, headers, rows, col_widths, num_fmts=None, highlight_rows=None):
        num_fmts = num_fmts or {}
        highlight_rows = highlight_rows or set()
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(start_row, ci, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[start_row].height = 24
        for idx, r in enumerate(rows):
            ri = start_row + 1 + idx
            is_hi = idx in highlight_rows
            fill = exam_fill if is_hi else (zebra if idx % 2 == 1 else None)
            for ci, val in enumerate(r, start=1):
                c = ws.cell(ri, ci, val)
                c.font = f_bold if (is_hi and ci in (1, len(headers))) else f_body
                if fill:
                    c.fill = fill
                c.border = bdr
                if ci in num_fmts:
                    c.number_format = num_fmts[ci]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
        for ci, w in enumerate(col_widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
        ws.freeze_panes = f"A{start_row + 1}"

    top3 = fig["call_top3_ordered"]
    other4 = [r["hub_code"] for r in fig["hub_table"][3:]]

    # --- Sheet 1: Executive_Summary ---
    ws = wb.active
    ws.title = "Executive_Summary"
    ws["A1"] = "Kattegat PayRail A/S: 2027 Group Internal Audit AML and Payment-Fraud Examination Triage (KPR-AML-2027)"
    ws["A1"].font = f_title
    ws["A2"] = (
        f"Recommendation: Schedule {', '.join(top3)} for Group Internal Audit's three mandatory 2027 onsite AML "
        f"and payment-fraud examinations for the 1 January 2027 cutover under KPR-AML-2027, and leave {', '.join(other4)} on routine monitoring."
    )
    ws["A2"].font = f_call
    ws["A2"].fill = call_fill
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.merge_cells("A2:J2")
    ws.row_dimensions[2].height = 28

    ws["A3"] = (
        f"Books closed 31 December 2026 | As-of compilation {WD.AS_OF} | Top-3 vs #4 margin: "
        f"{fig['margin_34_bps']:.2f} bps ({fig['margin_to_spread_ratio']:.2f}x max single-hub deviation "
        f"{fig['max_variant_spread_bps']:.2f} bps; {fig['margin_to_full_spread_ratio']:.2f}x max full hub spread "
        f"{fig['max_full_spread_bps']:.2f} bps)"
    )
    ws["A3"].font = f_note

    # Row order of hub_table maps by canonical hub row in channel sheets (rows 5..11 in sorted HUBS order)
    hub_to_ch_row = {h: 5 + i for i, h in enumerate(HUBS)}
    sum_rows = []
    for row_idx, r in enumerate(fig["hub_table"]):
        h = r["hub_code"]
        cr = hub_to_ch_row[h]
        er = 6 + row_idx
        sum_rows.append([
            r["rank_2027"],
            h,
            r["hub_name"],
            r["cleared_vol_2027_dkk_bn"],
            f"=Step1_Structuring_CR!H{cr}",
            f"=Step2_APP_CompetingRisks!H{cr}",
            f"=Step3_pKYC_MMPP!H{cr}",
            f"=E{er}+F{er}+G{er}",
            f"=H{er}*D{er}/10",
            r["examination_designation"],
        ])
    _style_table(
        ws, 5,
        [
            "Rank", "Hub Code", "Regional Clearing Hub", "2027 Cleared Vol (DKK bn)",
            "Ch1 Structuring (bps)", "Ch2 APP Fraud (bps)", "Ch3 pKYC Mule (bps)",
            "Total Exposure (bps)", "Gross 2027 Illicit (DKK M)", "2027 Examination Status",
        ],
        sum_rows,
        [8, 12, 30, 22, 20, 20, 20, 20, 22, 24],
        num_fmts={1: "0", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00", 9: "0.00"},
        highlight_rows={0, 1, 2},
    )
    ws["A14"] = (
        "Basis note: All three channel rates are mutually disjoint gross unmitigated illicit exposure rates in bps "
        "of APPROVED_2027 cleared DKK volume (1 bps = DKK 100,000 per DKK 1 bn). Top-3 capacity cap per KPR-AML-2027 Sec 2.1."
    )
    ws["A14"].font = f_note

    # --- Sheet 2: Step1_Structuring_CR ---
    ws1 = wb.create_sheet("Step1_Structuring_CR")
    ws1["A1"] = "Independent Step 1: 2027 Cross-Border Structuring Leakage (Regime-Stratified Dual-Channel Capture-Recapture)"
    ws1["A1"].font = f_title
    p1 = fig["step1_params"]
    ws1["A2"] = (
        f"System regime capture MLE: Normal days (916d) pA={p1['pA_norm']:.4f}, pB={p1['pB_norm']:.4f}; "
        f"Statutory close-freeze blocks (180d) pA={p1['pA_freeze']:.4f}, pB={p1['pB_freeze']:.4f}. "
        f"Projected onto APPROVED_2027 schedule (275 normal + 90 freeze days)."
    )
    ws1["A2"].font = f_note
    s1_rows = []
    for h in HUBS:
        b = fig["step1_bands"][h]
        s1_rows.append([
            h, WD.HUB_META[h]["name"],
            fig["variants_step1"]["v1_sys_3yr"][h],
            fig["variants_step1"]["v1_hub_chapman"][h],
            fig["variants_step1"]["v1_hub_lp"][h],
            fig["variants_step1"]["v1_sys_2yr"][h],
            fig["hurried_channels"]["s1_pooled_chapman"][h],
            fig["step1_unrounded"][h],
            f"{b[0]:.2f} to {b[1]:.2f}",
        ])
    _style_table(
        ws1, 4,
        [
            "Hub Code", "Regional Hub", "Golden Sys-Regime MLE", "Var: Hub Chapman",
            "Var: Hub Lincoln-Petersen", "Var: 2025-2026 MLE", "Hurried Pooled Chapman",
            "Committed 2027 Ch1 (bps)", "Admissible Band (bps)",
        ],
        s1_rows,
        [12, 28, 20, 18, 22, 18, 22, 22, 20],
        num_fmts={3: "0.00", 4: "0.00", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00"},
    )

    # --- Sheet 3: Step2_APP_CompetingRisks ---
    ws2 = wb.create_sheet("Step2_APP_CompetingRisks")
    ws2["A1"] = "Independent Step 2: 2027 Post-Sunset APP/BEC Fraud Loss (Non-Proportional Competing-Risk Weibull Integration)"
    ws2["A1"].font = f_title
    bal = fig["step2_balance"]
    ws2["A2"] = (
        f"Bilateral Clawback Pilot ends 31 Dec 2026 (AAR-OST clawback share {bal['aar_clawback_share']*100:.1f}%, "
        f"CPH-MTR {bal['cph_clawback_share']*100:.1f}%; mean ticket balanced at {bal['aar_clawback_mean_dkk_m']:.4f} vs "
        f"{bal['aar_nonclawback_mean_dkk_m']:.4f} DKK M). Post-sunset fraud integrated over 120 business days with clawback hazard = 0."
    )
    ws2["A2"].font = f_note
    s2_rows = []
    for h in HUBS:
        p2 = fig["step2_params"][h]
        b = fig["step2_bands"][h]
        s2_rows.append([
            h, p2["kF"], p2["etaF"], p2["kC"], p2["etaC"],
            fig["variants_step2"]["v2_na_1d"][h],
            fig["hurried_channels"]["s2_naive_delete"][h],
            fig["step2_unrounded"][h],
            f"{b[0]:.2f} to {b[1]:.2f}",
        ])
    _style_table(
        ws2, 4,
        [
            "Hub Code", "Fraud Shape kF", "Fraud Scale etaF", "Clear Shape kC", "Clear Scale etaC",
            "Var: Daily Nelson-Aalen", "Hurried Clawback Delete", "Committed 2027 Ch2 (bps)", "Admissible Band (bps)",
        ],
        s2_rows,
        [12, 16, 16, 16, 16, 22, 22, 22, 20],
        num_fmts={2: "0.000", 3: "0.00", 4: "0.000", 5: "0.00", 6: "0.00", 7: "0.00", 8: "0.00"},
    )

    # --- Sheet 4: Step3_pKYC_MMPP ---
    ws3 = wb.create_sheet("Step3_pKYC_MMPP")
    ws3["A1"] = "Independent Step 3: 2027 Perpetual-KYC Active Mule-Wallet Flow (2-State Continuous-Time MMPP MLE)"
    ws3["A1"].font = f_title
    ws3["A2"] = (
        "Exact 2-state MMPP matrix-exponential MLE separating true stationary mule occupancy pi1 = q01/(q01+q10) "
        "from state-dependent event-triggered review arrival intensities (nu0 clean vs nu1 mule)."
    )
    ws3["A2"].font = f_note
    s3_rows = []
    for h in HUBS:
        p3 = fig["step3_params"][h]
        b = fig["step3_bands"][h]
        s3_rows.append([
            h, p3["q01"], p3["q10"], p3["nu0"], p3["nu1"], p3["pi1"],
            fig["hurried_channels"]["s3_ctmc_noninformative"][h],
            fig["step3_unrounded"][h],
            f"{b[0]:.2f} to {b[1]:.2f}",
        ])
    _style_table(
        ws3, 4,
        [
            "Hub Code", "q01 (/yr)", "q10 (/yr)", "nu0 Clean (/yr)", "nu1 Mule (/yr)",
            "True Occupancy pi1", "Hurried Non-Info CTMC", "Committed 2027 Ch3 (bps)", "Admissible Band (bps)",
        ],
        s3_rows,
        [12, 12, 12, 16, 16, 18, 22, 22, 20],
        num_fmts={2: "0.000", 3: "0.000", 4: "0.000", 5: "0.000", 6: "0.0000", 7: "0.00", 8: "0.00"},
    )

    # --- Sheet 5: Falsification_Checks ---
    ws4 = wb.create_sheet("Falsification_Checks")
    ws4["A1"] = "Observable Archive Falsification Checks (F1, F2, F3) and Layer-1 Reconciliation Controls"
    ws4["A1"].font = f_title
    fal = fig["r5_falsification"]
    f_rows = [
        ["F1", "Freeze-block cross-channel overlap share m11/nA (all 7 hubs)", fal["F1_obs"], fal["F1_gold"], fal["F1_rival_pool"], "Refutes pooled Chapman"],
        ["F2", "AAR-OST minus CPH-MTR late (>35d) vs early (<=15d) fraud share contrast", fal["F2_obs"], fal["F2_gold"], fal["F2_rival_del"], "Refutes clawback row deletion"],
        ["F3", "Truncation-free 90d next-review prob contrast (KOL-SYD minus ODE-FYN)", fal["F3_obs"], fal["F3_gold"], fal["F3_rival_ctmc"], "Refutes non-informative CTMC / LOCF"],
        ["Composite", "Normalized RMSE = sqrt((e1/0.02)^2 + (e2/0.04)^2 + (e3/0.02)^2)", 0.0, fal["composite_rmse_gold"], fal["composite_rmse_reflex"], f"Golden {fal['composite_rmse_gold']:.2f} vs Reflex {fal['composite_rmse_reflex']:.2f}"],
    ]
    _style_table(
        ws4, 3,
        ["Check", "Observable Archive Statistic", "Observed Data", "Golden Prediction", "Hurried Rival Prediction", "Diagnostic Implication"],
        f_rows,
        [12, 54, 15, 18, 22, 32],
        num_fmts={3: "0.0000", 4: "0.0000", 5: "0.0000"},
    )

    # --- Sheet 6: Variant_Battery_64 ---
    ws5 = wb.create_sheet("Variant_Battery_64")
    ws5["A1"] = "Defensible Estimator Variants Across Steps 1, 2, and 3 (64/64 Cartesian Combinations Hold Exact Top-3)"
    ws5["A1"].font = f_title
    vb_rows = []
    for step_lbl, vdict in [
        ("Step 1 (Ch1)", fig["variants_step1"]),
        ("Step 2 (Ch2)", fig["variants_step2"]),
        ("Step 3 (Ch3)", fig["variants_step3"]),
    ]:
        for vname, vals in vdict.items():
            vb_rows.append([step_lbl, vname] + [vals[h] for h in HUBS])
    _style_table(
        ws5, 3,
        ["Step", "Variant Estimator"] + HUBS,
        vb_rows,
        [14, 22] + [12] * len(HUBS),
        num_fmts={ci: "0.00" for ci in range(3, 3 + len(HUBS))},
    )

    # --- Sheet 7: Rival_Routes_Audit ---
    ws6 = wb.create_sheet("Rival_Routes_Audit")
    ws6["A1"] = "Alternative and Shortcut Routes Audit (Total 2027 Projected Exposure in bps)"
    ws6["A1"].font = f_title
    rr_rows = []
    rr_rows.append(["Golden (all 3 steps right)", ", ".join(top3)] + [fig["total_all_bps"][h] for h in HUBS])
    for rkey, rlabel in [
        ("S1_dropped", "Drop Step 1 (pooled Chapman)"),
        ("S2_dropped", "Drop Step 2 (delete clawbacks)"),
        ("S3_dropped", "Drop Step 3 (non-informative CTMC)"),
        ("reflex", "Reflex route (all 3 hurried)"),
        ("rigorous", "Rigorous standard (pooled + delete + LOCF)"),
        ("direct", "Direct raw archive counts"),
        ("cutoff", "Cutoff filters (drop freeze, dur>=20d, rev>=4)"),
        ("generous", "Generous over-correction"),
    ]:
        rd = fig["routes_totals"][rkey]
        rr_rows.append([rlabel, ", ".join(rd["top3_ordered"])] + [rd["totals"][h] for h in HUBS])
    _style_table(
        ws6, 3,
        ["Route", "Resulting Top-3 Call"] + HUBS,
        rr_rows,
        [38, 28] + [11] * len(HUBS),
        num_fmts={ci: "0.00" for ci in range(3, 3 + len(HUBS))},
        highlight_rows={0},
    )

    # --- Sheet 8: Filing_Conventions ---
    ws7 = wb.create_sheet("Filing_Conventions")
    ws7["A1"] = "KPR-AML-2027 Filing Conventions, Exclusions, and Reconciliation Controls"
    ws7["A1"].font = f_title
    r1 = fig["r1_controls"]
    ab = fig["sf_ablations"]
    conv_rows = [
        ["Reporting close", "31 December 2026 closed commercial instant-rail archives; compilation as-of 9 January 2027"],
        ["Scope exclusions", "INTERNAL_TREASURY_NOSTRO (b7), LEGACY_CUSTODY_SANDBOX (b8), retail card issuance fees, and ATM cash logistics excluded"],
        ["ETL shard b5 reconciliation", f"2026-12-18 companion shard b5 reconciled via a1 keys (+{r1['b5_added_conf']} confirmed alerts); omitting b5 shifts all hubs <= {ab['no_b5']['max_tot_diff_bps_3dp']:.3f} bps unrounded ({ab['no_b5']['max_tot_diff_bps_2dp']:.2f} bps rounded; same Top-3 call)"],
        ["Deduplicated archive counts", f"TM confirmed {r1['tm_confirmed_unique']:,}; FIU confirmed {r1['fiu_confirmed_unique']:,}; Overlap {r1['overlap_confirmed']:,}; APP disputes {r1['app_unique_rows']:,}; pKYC reviews {r1['pkyc_unique_reviews']:,} across {r1['pkyc_active_wallets']:,} active wallets"],
        ["Planning supersession", "APPROVED_2027 rows in clearing_plan_2027 and ops_schedule_2027 supersede DRAFT_2026"],
        ["Optimization stability", "All three channel MLEs are deterministic closed-form or globally convergent matrix-exponential/Weibull solutions invariant to starting values"],
    ]
    _style_table(ws7, 3, ["Convention", "Applied Supervisory Basis"], conv_rows, [28, 95])

    out_path = os.path.join(golden_dir, GF["xlsx"])
    wb.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_XLSX_STAMP
    postprocess.normalize_ooxml(
        out_path, creator, last_by, created, modified,
        title="Kattegat PayRail 2027 Group Internal Audit AML and Fraud Triage",
        excel=True, company=WD.ORG,
    )
    return out_path


def _make_stacked_chart_png(fig):
    """Render clean stacked horizontal bar chart to PNG bytes with Software=None (container-gate clean)."""
    rows = fig["hub_table"]
    hubs = [r["hub_code"] for r in rows][::-1]
    c1 = np.array([r["ch1_structuring_bps"] for r in rows][::-1])
    c2 = np.array([r["ch2_app_fraud_bps"] for r in rows][::-1])
    c3 = np.array([r["ch3_pkyc_mule_bps"] for r in rows][::-1])
    tot = c1 + c2 + c3

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CCCCCC"})
    f, ax = plt.subplots(figsize=(8.6, 4.3), dpi=180)
    y = np.arange(len(hubs))
    ax.barh(y, c1, height=0.58, color="#1B365D", label="Ch1: Cross-Border Structuring")
    ax.barh(y, c2, left=c1, height=0.58, color="#C85A32", label="Ch2: Post-Sunset APP/BEC Fraud")
    ax.barh(y, c3, left=c1 + c2, height=0.58, color="#3A7CA5", label="Ch3: Active pKYC Mule-Wallet Flow")

    # Separator line between Top 3 (indices 4, 5, 6) and Routine Monitoring (0, 1, 2, 3)
    ax.axhline(3.5, color="#B22222", linestyle="--", linewidth=1.3)
    ax.text(63.2, 3.63, "Mandatory Onsite Exam Cap (Top 3 Hubs)", color="#B22222", fontsize=8.5, fontweight="bold", ha="right")

    for yi, tv in enumerate(tot):
        tag = "  [EXAM]" if yi >= 4 else ""
        ax.text(tv + 0.8, yi, f"{tv:.2f} bps{tag}", va="center", fontsize=8.8,
                fontweight="bold" if yi >= 4 else "normal", color="#1B365D" if yi >= 4 else "#444444")

    ax.set_yticks(y)
    ax.set_yticklabels(hubs, fontsize=9.5, fontweight="bold")
    ax.set_xlim(0, 68)
    ax.set_xlabel("Projected 2027 Unmitigated Illicit Exposure (bps of 2027 Cleared DKK Volume)", fontsize=9.2)
    ax.set_title(
        f"ODE-FYN, AAR-OST, and ESB-VST Clear #4 ROS-SJL by {fig['margin_34_bps']:.2f} bps Across All Three Channels",
        fontsize=10.5, fontweight="bold", pad=10, color="#1B365D",
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.legend(loc="lower right", frameon=True, fontsize=8.3)
    plt.tight_layout()

    buf = io.BytesIO()
    f.savefig(buf, format="png", dpi=180, metadata={"Software": None})
    plt.close(f)
    buf.seek(0)
    return buf


def _make_rival_chart_png(fig):
    """Render clean comparison chart of Golden vs Reflex/Rigorous rankings, Software=None."""
    hubs = [r["hub_code"] for r in fig["hub_table"]]
    g_vals = [fig["total_all_bps"][h] for h in hubs]
    r_vals = [fig["routes_totals"]["reflex"]["totals"][h] for h in hubs]

    f, ax = plt.subplots(figsize=(8.4, 3.8), dpi=180)
    x = np.arange(len(hubs))
    w = 0.36
    ax.bar(x - w / 2, g_vals, width=w, color="#1B365D", label="KPR-AML-2027 Full Model (Top-3: ODE-FYN, AAR-OST, ESB-VST)")
    ax.bar(x + w / 2, r_vals, width=w, color="#B8C4D0", label="Standard Shortcut Route (Top-3: CPH-MTR, KOL-SYD, ROS-SJL)")
    ax.set_xticks(x)
    ax.set_xticklabels(hubs, fontsize=9.2, fontweight="bold")
    ax.set_ylabel("Projected 2027 Total Exposure (bps)", fontsize=9.2)
    ax.set_ylim(0, 74)
    ax.set_title("Shortcut Estimators Reverse Every Slot of the Three-Hub Examination Slate", fontsize=10.3, fontweight="bold", color="#1B365D")
    for xi, (gv, rv) in enumerate(zip(g_vals, r_vals)):
        ax.text(xi - w / 2, gv + 1.0, f"{gv:.1f}", ha="center", fontsize=8, fontweight="bold", color="#1B365D")
        ax.text(xi + w / 2, rv + 1.0, f"{rv:.1f}", ha="center", fontsize=8, color="#555555")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.legend(loc="upper right", frameon=True, fontsize=8.0)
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
    SLATE = RGBColor(0x4A, 0x55, 0x68)
    ACCENT = RGBColor(0xC8, 0x5A, 0x32)
    TEXT = RGBColor(0x1A, 0x20, 0x2C)

    top3 = fig["call_top3_ordered"]
    other4 = [r["hub_code"] for r in fig["hub_table"][3:]]

    def _header(slide, title_text, slide_num):
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Calibri"
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = NAVY

        ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Kattegat PayRail A/S  |  KPR-AML-2027 Group Internal Audit Cutover Review  |  Books Close 31 Dec 2026  |  Slide {slide_num} of 6"
        fp.font.name = "Calibri"
        fp.font.size = Pt(9)
        fp.font.color.rgb = SLATE

    def _body_bullets(slide, left, top, width, height, items, font_pt=13.5):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
        tf = tb.text_frame
        tf.word_wrap = True
        for i, item in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = item
            p.font.name = "Calibri"
            p.font.size = Pt(font_pt)
            p.font.color.rgb = TEXT
            p.space_after = Pt(8)

    # Slide 1: Executive Decision Call + Stacked Breakdown Chart
    s1 = prs.slides.add_slide(blank)
    _header(s1, f"Schedule {', '.join(top3)} for 2027 Mandatory Onsite AML and Fraud Examinations", 1)
    _body_bullets(s1, 0.6, 1.25, 12.1, 0.95, [
        f"Audit Call: Place Group Internal Audit's three mandatory 2027 onsite examinations for the 1 January 2027 cutover at {', '.join(top3)} "
        f"({fig['total_all_bps'][top3[0]]:.2f}, {fig['total_all_bps'][top3[1]]:.2f}, and {fig['total_all_bps'][top3[2]]:.2f} bps); "
        f"retain {', '.join(other4)} on routine monitoring (#4 ROS-SJL sits at {fig['total_all_bps']['ROS-SJL']:.2f} bps, {fig['margin_34_bps']:.2f} bps behind #3).",
    ], font_pt=13.5)
    s1.shapes.add_picture(_make_stacked_chart_png(fig), Inches(1.2), Inches(2.25), width=Inches(10.8))

    # Slide 2: Independent Step 1
    s2 = prs.slides.add_slide(blank)
    p1 = fig["step1_params"]
    fal = fig["r5_falsification"]
    _header(s2, f"Step 1: Close-Freeze Capture Collapse Elevates ESB-VST Structuring to {fig['step1_all_bps']['ESB-VST']:.2f} bps", 2)
    _body_bullets(s2, 0.6, 1.35, 12.1, 5.2, [
        f"Observation mechanism: Across the 180 historical statutory close-freeze days (2024 to 2026), automated TM alert capture fell from {p1['pA_norm']:.3f} to {p1['pA_freeze']:.3f} and FIU Section 26 capture fell from {p1['pB_norm']:.3f} to {p1['pB_freeze']:.3f}.",
        f"Why marginal monitoring looks flat: ESB-VST's structuring intensity surged during freeze windows so observed daily TM alerts stayed nearly flat ({p1['esb_tm_norm_day']:.3f} normal vs {p1['esb_tm_freeze_day']:.3f} freeze/day), masking the jump unless joined to clearing_ops_calendar_2024_2026.csv.",
        f"Archive falsification (F1): Observed freeze-block cross-channel overlap share m11/nA dropped to {fal['F1_obs']:.4f}, directly matching the regime-stratified model ({fal['F1_gold']:.4f}) and refuting pooled Chapman ({fal['F1_rival_pool']:.4f}).",
        f"2027 projection (90 freeze + 275 normal days): ESB-VST {fig['step1_all_bps']['ESB-VST']:.2f} bps (band {fig['step1_bands']['ESB-VST'][0]:.2f} to {fig['step1_bands']['ESB-VST'][1]:.2f}), ROS-SJL {fig['step1_all_bps']['ROS-SJL']:.2f}, KOL-SYD {fig['step1_all_bps']['KOL-SYD']:.2f}, AAR-OST {fig['step1_all_bps']['AAR-OST']:.2f}, ODE-FYN {fig['step1_all_bps']['ODE-FYN']:.2f}, CPH-MTR {fig['step1_all_bps']['CPH-MTR']:.2f}, AAL-NRD {fig['step1_all_bps']['AAL-NRD']:.2f}.",
        f"Shortcut failure: Pooling freeze and normal days drops ESB-VST to {fig['hurried_channels']['s1_pooled_chapman']['ESB-VST']:.2f} bps and displaces ESB-VST out of the Top 3.",
    ])

    # Slide 3: Independent Step 2
    s3 = prs.slides.add_slide(blank)
    bal = fig["step2_balance"]
    p2_aar, p2_cph = fig["step2_params"]["AAR-OST"], fig["step2_params"]["CPH-MTR"]
    _header(s3, f"Step 2: Clawback Pilot Sunset Lifts AAR-OST APP Fraud to {fig['step2_all_bps']['AAR-OST']:.2f} bps and Cuts CPH-MTR", 3)
    _body_bullets(s3, 0.6, 1.35, 12.1, 5.2, [
        f"Structural 2027 break: The 2023 to 2026 Temporary Bilateral Clawback Pilot ends 31 December 2026. Historically it resolved {bal['aar_clawback_share']*100:.1f}% of AAR-OST disputes and {bal['cph_clawback_share']*100:.1f}% of CPH-MTR disputes before forensic adjudication.",
        f"Non-proportional competing hazards: Clawback rows pass calendar-year and DKK-amount balance ({bal['aar_clawback_mean_dkk_m']:.4f} vs {bal['aar_nonclawback_mean_dkk_m']:.4f} DKK M), but fraud resolves late in AAR-OST (kF={p2_aar['kF']:.2f}, kC={p2_aar['kC']:.2f}) and early in CPH-MTR (kF={p2_cph['kF']:.2f}, kC={p2_cph['kC']:.2f}).",
        f"Archive falsification (F2): Observed late (>35d) minus early (<=15d) conditional fraud share contrast between AAR-OST and CPH-MTR is +{fal['F2_obs']:.4f} (model prediction +{fal['F2_gold']:.4f}), refuting naive clawback deletion (0.0000).",
        f"2027 post-sunset projection: AAR-OST {fig['step2_all_bps']['AAR-OST']:.2f} bps (band {fig['step2_bands']['AAR-OST'][0]:.2f} to {fig['step2_bands']['AAR-OST'][1]:.2f}), CPH-MTR {fig['step2_all_bps']['CPH-MTR']:.2f} ({fig['step2_bands']['CPH-MTR'][0]:.2f} to {fig['step2_bands']['CPH-MTR'][1]:.2f}), KOL-SYD {fig['step2_all_bps']['KOL-SYD']:.2f}, ROS-SJL {fig['step2_all_bps']['ROS-SJL']:.2f}, ODE-FYN {fig['step2_all_bps']['ODE-FYN']:.2f}, AAL-NRD {fig['step2_all_bps']['AAL-NRD']:.2f}, ESB-VST {fig['step2_all_bps']['ESB-VST']:.2f}.",
        f"Shortcut failure: Deleting clawbacks halves AAR-OST to {fig['hurried_channels']['s2_naive_delete']['AAR-OST']:.2f} bps and doubles CPH-MTR to {fig['hurried_channels']['s2_naive_delete']['CPH-MTR']:.2f} bps, putting CPH-MTR falsely at #1.",
    ])

    # Slide 4: Independent Step 3
    s4 = prs.slides.add_slide(blank)
    p3_ode, p3_kol = fig["step3_params"]["ODE-FYN"], fig["step3_params"]["KOL-SYD"]
    _header(s4, f"Step 3: Sleeper-Mule Review Bias Places ODE-FYN pKYC Illicit Flow First at {fig['step3_all_bps']['ODE-FYN']:.2f} bps", 4)
    _body_bullets(s4, 0.6, 1.35, 12.1, 5.2, [
        f"State-dependent pKYC touchpoints: Event-triggered review rates differ sharply between states: ODE-FYN sleeper mules trigger reviews 4.5x less often than clean wallets (nu1/nu0={p3_ode['nu1_over_nu0']:.2f}), while KOL-SYD noisy mules trigger reviews 4.1x more often (nu1/nu0={p3_kol['nu1_over_nu0']:.2f}).",
        f"Archive falsification (F3): Truncation-free 90-day next-review arrival probability contrast (KOL-SYD minus ODE-FYN) is +{fal['F3_obs']:.4f} (MMPP prediction +{fal['F3_gold']:.4f}), refuting state-independent review models (0.0000).",
        f"Exact 2-state continuous-time MMPP occupancy: ODE-FYN true stationary mule occupancy is {p3_ode['pi1']*100:.2f}% vs KOL-SYD {p3_kol['pi1']*100:.2f}%.",
        f"2027 pKYC projection: ODE-FYN {fig['step3_all_bps']['ODE-FYN']:.2f} bps (band {fig['step3_bands']['ODE-FYN'][0]:.2f} to {fig['step3_bands']['ODE-FYN'][1]:.2f}), ESB-VST {fig['step3_all_bps']['ESB-VST']:.2f} ({fig['step3_bands']['ESB-VST'][0]:.2f} to {fig['step3_bands']['ESB-VST'][1]:.2f}), KOL-SYD {fig['step3_all_bps']['KOL-SYD']:.2f} ({fig['step3_bands']['KOL-SYD'][0]:.2f} to {fig['step3_bands']['KOL-SYD'][1]:.2f}), CPH-MTR {fig['step3_all_bps']['CPH-MTR']:.2f}, AAR-OST {fig['step3_all_bps']['AAR-OST']:.2f}, ROS-SJL {fig['step3_all_bps']['ROS-SJL']:.2f}, AAL-NRD {fig['step3_all_bps']['AAL-NRD']:.2f}.",
        f"Shortcut failure: Standard non-informative CTMC or LOCF collapses ODE-FYN to {fig['hurried_channels']['s3_ctmc_noninformative']['ODE-FYN']:.2f} / {fig['hurried_channels']['s3_midpoint_locf']['ODE-FYN']:.2f} bps and inflates KOL-SYD to {fig['hurried_channels']['s3_ctmc_noninformative']['KOL-SYD']:.2f} bps.",
    ])

    # Slide 5: Rival Comparison & 64-Variant Robustness
    s5 = prs.slides.add_slide(blank)
    _header(s5, "All 64 Estimator Combinations Hold ODE-FYN, AAR-OST, and ESB-VST With Zero Flips", 5)
    s5.shapes.add_picture(_make_rival_chart_png(fig), Inches(0.9), Inches(1.25), width=Inches(11.3))
    _body_bullets(s5, 0.7, 5.85, 11.9, 1.0, [
        f"Stability check: 64/64 Cartesian variants (4 Step-1 x 4 Step-2 x 4 Step-3 estimators) produce identical Top-3 ({', '.join(top3)}), with minimum #3-#4 margin {fig['cartesian_64_summary']['min_margin_34']:.2f} bps and composite falsification RMSE {fal['composite_rmse_gold']:.2f} vs {fal['composite_rmse_reflex']:.2f} on shortcuts.",
    ], font_pt=12.0)

    # Slide 6: 2027 Examination Rollout & Reconciliation Summary
    s6 = prs.slides.add_slide(blank)
    r1 = fig["r1_controls"]
    ab = fig["sf_ablations"]
    _header(s6, "2027 Onsite Examination Priority Schedule and Archive Reconciliation Controls", 6)
    rows_tbl = [
        ["Rank", "Hub", "Ch1 (bps)", "Ch2 (bps)", "Ch3 (bps)", "Total (bps)", "Gross DKK M", "Designation"],
    ] + [
        [
            str(r["rank_2027"]), r["hub_code"], f"{r['ch1_structuring_bps']:.2f}",
            f"{r['ch2_app_fraud_bps']:.2f}", f"{r['ch3_pkyc_mule_bps']:.2f}",
            f"{r['total_unmitigated_illicit_bps']:.2f}", f"{r['total_gross_dkk_m']:.2f}",
            r["examination_designation"],
        ]
        for r in fig["hub_table"]
    ]
    tbl_shape = s6.shapes.add_table(len(rows_tbl), 8, Inches(0.6), Inches(1.35), Inches(12.1), Inches(3.8))
    tbl = tbl_shape.table
    for ri, row in enumerate(rows_tbl):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(11 if ri > 0 else 11.5)
            p.font.bold = (ri == 0 or ri <= 3)
            p.alignment = PP_ALIGN.RIGHT if ci in (0, 2, 3, 4, 5, 6) else PP_ALIGN.LEFT
            if ri == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
                p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif ri <= 3:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xFD, 0xEB, 0xD0)
                p.font.color.rgb = TEXT
            else:
                p.font.color.rgb = TEXT

    _body_bullets(s6, 0.6, 5.4, 12.1, 1.4, [
        f"Archive controls: Conformed {r1['tm_confirmed_unique']:,} confirmed TM alerts (including +{r1['b5_added_conf']} from 2026-12-18 ETL shard b5), {r1['fiu_confirmed_unique']:,} FIU inquiries ({r1['overlap_confirmed']:,} overlaps), {r1['app_unique_rows']:,} APP disputes, and {r1['pkyc_unique_reviews']:,} pKYC reviews across {r1['pkyc_active_wallets']:,} active wallets.",
        f"Scope & sensitivity: Excluded out-of-scope drops b7/b8, retail card fees, and ATM logistics per KPR-AML-2027 Sec 1.3; omitting b5 shifts hubs by <= {ab['no_b5']['max_tot_diff_bps_3dp']:.3f} bps unrounded ({ab['no_b5']['max_tot_diff_bps_2dp']:.2f} bps rounded) with zero rank change.",
    ], font_pt=12.0)

    out_path = os.path.join(golden_dir, GF["pptx"])
    prs.save(out_path)
    _, creator, last_by, created, modified = WD.GOLDEN_PPTX_STAMP
    postprocess.normalize_pptx(
        out_path, creator, last_by, created, modified,
        title="Kattegat PayRail 2027 Group Internal Audit AML and Fraud Cutover Briefing",
        company=WD.ORG,
    )
    return out_path


def main():
    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(golden_dir)
    fig = _load_figures()
    p_csv = _write_csv(golden_dir, fig)
    p_xlsx = _write_xlsx(golden_dir, fig)
    p_pptx = _write_pptx(golden_dir, fig)
    postprocess.own_mtimes(golden_dir, WD.GOLDEN_EXPORTED)
    for p in (p_csv, p_xlsx, p_pptx):
        print(f"Wrote {os.path.basename(p)} ({os.path.getsize(p):,} bytes)")


if __name__ == "__main__":
    main()
