#!/usr/bin/env python3
"""Stage 3 golden deliverable builder and archive packager for task4 v20 (Unified Conserved Edition)."""
import csv
import datetime as dt
import io
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import postprocess  # noqa: E402

NAVY = RGBColor(0x0F, 0x3D, 0x5E)
TEAL = RGBColor(0x0E, 0x74, 0x90)
AMBER = RGBColor(0xB4, 0x53, 0x09)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HIGHLIGHT = RGBColor(0xE0, 0xF2, 0xFE)

TARGET_STAMPS = {
    "kmdn_assay_catalog_fy24_fy26.csv": dt.datetime(2026, 11, 25, 4, 12, 10, tzinfo=dt.timezone.utc),
    "prefectural_clinic_mergers_fy25.tsv": dt.datetime(2026, 11, 26, 2, 18, 44, tzinfo=dt.timezone.utc),
    "consortium_equipment_quotes_fy27.json": dt.datetime(2026, 11, 26, 6, 41, 22, tzinfo=dt.timezone.utc),
    "cryobank_liquid_nitrogen_deliveries_fy25_fy26.csv": dt.datetime(2026, 12, 1, 1, 27, 36, tzinfo=dt.timezone.utc),
    "biosafety_cabinet_certifications_fy25_fy26.xml": dt.datetime(2026, 12, 1, 4, 53, 14, tzinfo=dt.timezone.utc),
    "prefectural_clinic_referrals_fy24_fy26.tsv": dt.datetime(2026, 12, 2, 3, 14, 52, tzinfo=dt.timezone.utc),
    "lab_specimen_intakes_fy24_fy26.csv": dt.datetime(2026, 12, 2, 7, 38, 18, tzinfo=dt.timezone.utc),
    "interlab_courier_transfers_fy24_fy26.csv": dt.datetime(2026, 12, 2, 8, 22, 40, tzinfo=dt.timezone.utc),
    "external_reference_invoices_fy24_fy26.jsonl": dt.datetime(2026, 12, 3, 2, 47, 12, tzinfo=dt.timezone.utc),
    "analyzer_screening_batches_fy24_fy26.parquet": dt.datetime(2026, 12, 3, 6, 55, 28, tzinfo=dt.timezone.utc),
    "prefectural_fy27_referral_commitments.csv": dt.datetime(2026, 12, 3, 8, 19, 4, tzinfo=dt.timezone.utc),
    "consortium_ops_correspondence_2026.html": dt.datetime(2026, 12, 4, 1, 12, 30, tzinfo=dt.timezone.utc),
    "kmdn_fy2027_capital_charter.txt": dt.datetime(2026, 12, 4, 3, 30, 0, tzinfo=dt.timezone.utc),
}

GOLDEN_CSV_STAMP = dt.datetime(2026, 12, 7, 5, 23, 18, tzinfo=dt.timezone.utc)
PPTX_CREATED = "2026-12-07T02:14:00Z"
PPTX_MODIFIED = "2026-12-08T07:42:00Z"


def _fig_to_clean_png_bytes(fig):
    raw = io.BytesIO()
    fig.savefig(raw, format="png", dpi=180, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)
    raw.seek(0)
    im = Image.open(raw).convert("RGB")
    clean = io.BytesIO()
    im.save(clean, format="PNG", optimize=False)
    return clean.getvalue()


def _add_header(slide, title_text, subtitle_text, page_num):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(11.4), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = WHITE

    sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.56), Inches(11.4), Inches(0.3))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = subtitle_text
    sp.font.name = "Calibri"
    sp.font.size = Pt(11.5)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.23), Inches(0.28))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = f"Kansai Molecular Diagnostics and Biobank Consortium | FY2027 Capital Procurement Brief (As-Of 2026-12-04)   |   Slide {page_num} of 6"
    fp.font.name = "Calibri"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED
    fp.alignment = PP_ALIGN.RIGHT


def _add_kpi_card(slide, left, top, width, height, label, value, sub, accent=TEAL):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = LIGHT_BG
    box.line.color.rgb = BORDER
    box.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.16), Inches(width - 0.32), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = label
    p1.font.name = "Calibri"
    p1.font.size = Pt(10.5)
    p1.font.bold = True
    p1.font.color.rgb = MUTED

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = "Calibri"
    p2.font.size = Pt(23)
    p2.font.bold = True
    p2.font.color.rgb = NAVY
    p2.space_before = Pt(3)

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.name = "Calibri"
    p3.font.size = Pt(10)
    p3.font.color.rgb = SLATE
    p3.space_before = Pt(2)


def _add_bullets(slide, left, top, width, height, heading, items, font_size=12.0):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = "Calibri"
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = NAVY

    for item in items:
        p = tf.add_paragraph()
        p.text = f"- {item}"
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.color.rgb = SLATE
        p.space_before = Pt(5.5)


def _style_table(table, headers, rows, col_widths, highlight_row=None, font_size=9.5):
    for c_i, w in enumerate(col_widths):
        table.columns[c_i].width = Inches(w)
    for c_i, h in enumerate(headers):
        cell = table.cell(0, c_i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Calibri"
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.RIGHT if c_i >= 2 else PP_ALIGN.LEFT

    for r_i, rvals in enumerate(rows, 1):
        bg = HIGHLIGHT if (highlight_row is not None and r_i == highlight_row) else (LIGHT_BG if r_i % 2 == 0 else WHITE)
        for c_i, val in enumerate(rvals):
            cell = table.cell(r_i, c_i)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.bold = (highlight_row is not None and r_i == highlight_row)
            p.font.color.rgb = NAVY if (highlight_row is not None and r_i == highlight_row) else SLATE
            p.alignment = PP_ALIGN.RIGHT if c_i >= 2 else PP_ALIGN.LEFT


def _chart_ranking(figures):
    slate = figures["slate"]
    labs = [r["lab_name"] for r in slate][::-1]
    yields = [r["priority_yield_jpy_m_per_100m"] for r in slate][::-1]
    avoided = [r["fy2027_avoided_spend_jpy_m"] for r in slate][::-1]
    colors = ["#0E7490" if nm == figures["winner"]["lab_name"] else "#64748B" for nm in labs]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), sharey=True)
    y_pos = np.arange(len(labs))
    ax1.barh(y_pos, yields, color=colors, height=0.66)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labs, fontsize=9.5)
    ax1.set_xlabel("Priority Yield (JPY M avoided / JPY 100M capex)", fontsize=9.5)
    ax1.set_title("Priority Yield Ranking (Charter Criterion)", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.set_xlim(0, max(yields) * 1.18)
    for idx, v in enumerate(yields):
        ax1.text(v + 6, idx, f"{v:.1f}", va="center", fontsize=8.5, fontweight="bold" if idx == len(labs) - 1 else "normal")

    ax2.barh(y_pos, avoided, color=colors, height=0.66)
    ax2.set_xlabel("Gross FY2027 Avoided Outsourcing Spend (JPY M)", fontsize=9.5)
    ax2.set_title("Gross Avoided Spend (Convergent Criterion)", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    ax2.set_xlim(0, max(avoided) * 1.18)
    for idx, v in enumerate(avoided):
        ax2.text(v + 12, idx, f"JPY {v:.1f}M", va="center", fontsize=8.5, fontweight="bold" if idx == len(labs) - 1 else "normal")

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def _chart_step1_demand(figures):
    labs = ["Osaka-Kita", "Kobe-Chuo", "Kyoto-Sakyo", "Sakai-Minami", "Toyonaka"]
    slate_by = {r["lab_name"]: r for r in figures["slate"]}
    d_gold = [slate_by[nm]["fy2027_organic_demand"] / 1000.0 for nm in labs]
    c_gold = [slate_by[nm]["fy2027_effective_capacity"] / 1000.0 for nm in labs]

    fig, ax = plt.subplots(figsize=(6.3, 4.0))
    x = np.arange(len(labs))
    w = 0.36
    ax.bar(x - w / 2, d_gold, width=w, label="FY2027 Organic Demand (k)", color="#0F3D5E")
    ax.bar(x + w / 2, c_gold, width=w, label="FY2027 Effective Capacity (k)", color="#0E7490")
    ax.set_xticks(x)
    ax.set_xticklabels(labs, rotation=16, ha="right", fontsize=9)
    ax.set_ylabel("Specimens (thousands)", fontsize=9.5)
    ax.set_title("FY2027 Organic Demand vs. Effective Screening Capacity", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(frameon=False, fontsize=8.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i, (dv, cv) in enumerate(zip(d_gold, c_gold)):
        ax.text(i - w / 2, dv + 4, f"{dv:.1f}k", ha="center", fontsize=8)
        ax.text(i + w / 2, cv + 4, f"{cv:.1f}k", ha="center", fontsize=8)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def _chart_step2_tariff(figures):
    s2 = figures["step2"]
    diag = figures["diagnostics"]
    labels = ["GEKS-Fisher\n(Kyoto-Sakyo)", "Chained Fisher\n(Kyoto-Sakyo)", "Chained Tornqvist\n(Kyoto-Sakyo)"]
    gaps = [
        diag["s2_circ_kyo_geks_pct"],
        diag["s2_circ_kyo_chained_fisher_pct"],
        diag["s2_circ_kyo_chained_tornqvist_pct"],
    ]
    colors = ["#0E7490", "#B45309", "#D97706"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.8))
    x = np.arange(len(labels))
    ax1.bar(x, gaps, color=colors, width=0.55)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.0)
    ax1.set_ylabel("24-Month Core Circularity Gap (%)", fontsize=9)
    ax1.set_title("Kyoto-Sakyo Circularity Test", fontsize=10, fontweight="bold", color="#0F3D5E")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.set_ylim(0, max(gaps) * 1.25)
    for i, g in enumerate(gaps):
        ax1.text(i, g + 1.0, f"{g:.2f}%", ha="center", fontsize=8.5, fontweight="bold")

    k_labels = ["Net GEKS\nKyoto-Sakyo", "Unnetted Chain\nKyoto-Sakyo", "Net GEKS\nKobe-Chuo"]
    k_vals = [s2["Kyoto_Sakyo_u27"], s2["hurried_Kyoto_u27"], s2["Kobe_Chuo_u27"]]
    k_cols = ["#0E7490", "#B45309", "#0F3D5E"]
    ax2.bar(np.arange(3), k_vals, color=k_cols, width=0.55)
    ax2.set_xticks(np.arange(3))
    ax2.set_xticklabels(k_labels, fontsize=8.0)
    ax2.set_ylabel("Mid-FY2027 Net Spread (JPY)", fontsize=9)
    ax2.set_title("Net Outsourcing Spread (JPY/spec)", fontsize=10, fontweight="bold", color="#0F3D5E")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.set_ylim(0, max(k_vals) * 1.2)
    for i, v in enumerate(k_vals):
        ax2.text(i, v + 220, f"JPY {v:,}", ha="center", fontsize=8, fontweight="bold")

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def _chart_step3_capacity(figures):
    diag = figures["diagnostics"]
    labels = ["Observed\nLow-Risk k=8", "Imperfect-Assay\nMLE (Selected)", "Perfect-Assay\nSe=Sp=1 MLE", "Pool-Average\nCloglog GLM"]
    vals = [
        diag["s3_low_k8_obs"],
        diag["s3_low_k8_golden"],
        diag["s3_low_k8_perfect"],
        diag["s3_low_k8_cloglog"],
    ]
    colors = ["#0F3D5E", "#0E7490", "#B45309", "#DC2626"]

    fig, ax = plt.subplots(figsize=(6.3, 3.8))
    x = np.arange(len(labels))
    ax.bar(x, vals, color=colors, width=0.55)
    ax.axhline(vals[0], color="#0F3D5E", linestyle=":", linewidth=1.2, alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("Stage-1 Pool Positivity Rate", fontsize=9.5)
    ax.set_title(f"Low-Risk k=8 Positivity Closure (n={diag['s3_low_k8_n_pools']:,} pools)", fontsize=10.5, fontweight="bold", color="#0F3D5E")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_ylim(0, max(vals) * 1.22)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.008, f"{v:.4f}", ha="center", fontsize=8.5, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _fig_to_clean_png_bytes(fig)


def write_csv_deliverable(figures, golden_dir):
    csv_path = golden_dir / "kansai_fy2027_lab_slate.csv"
    fieldnames = [
        "rank",
        "lab_name",
        "prefecture",
        "capex_jpy_m",
        "fy2027_organic_demand",
        "fy2027_effective_capacity",
        "fy2027_overflow_specimens",
        "fy2027_net_spread_jpy",
        "fy2027_avoided_spend_jpy_m",
        "priority_yield_jpy_m_per_100m",
        "award_status",
        "t1_oncology_share",
        "annual_tariff_inflation_pct",
        "estimated_assay_specificity",
    ]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in figures["slate"]:
            w.writerow({k: row[k] for k in fieldnames})
    return csv_path


def write_pptx_deliverable(figures, golden_dir):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    w = figures["winner"]
    s1 = figures["step1"]
    s2 = figures["step2"]
    s3 = figures["step3"]
    diag = figures["diagnostics"]
    slate = figures["slate"]
    routes = figures["routes"]
    ps = figures["panel_stats"]

    # Slide 1: Direct Flagship Host Recommendation
    sl1 = prs.slides.add_slide(blank)
    _add_header(
        sl1,
        f"Recommendation: Award FY2027 Flagship Installation to {w['lab_name']}",
        "Single-facility molecular-assay core appropriation under the JPY 250.0M KMDN capital ceiling",
        1,
    )
    _add_kpi_card(sl1, 0.55, 1.25, 2.9, 1.45, "SELECTED FLAGSHIP HOST", w["lab_name"], f"Kyoto Prefecture | Capex JPY {w['capex_jpy_m']:.1f}M", accent=TEAL)
    _add_kpi_card(sl1, 3.65, 1.25, 2.9, 1.45, "PRIORITY YIELD", f"{w['priority_yield']:.1f}", f"JPY M avoided / JPY 100M (+{w['yield_margin']:.1f} vs #2)", accent=NAVY)
    _add_kpi_card(sl1, 6.75, 1.25, 2.9, 1.45, "AVOIDED FY2027 SPEND", f"JPY {w['avoided_spend_jpy_m']:.1f}M", f"+JPY {w['gross_margin_jpy_m']:.1f}M above #2 {w['gross_runner_up']}", accent=TEAL)
    _add_kpi_card(sl1, 9.85, 1.25, 2.93, 1.45, "METHOD CONVERGENCE", "Unanimous #1", f"Yield {w['variant_kyoto_yield_min']:.1f}-{w['variant_kyoto_yield_max']:.1f} across index/routing/MLE specs", accent=AMBER)

    _add_bullets(
        sl1, 0.55, 3.05, 6.1, 3.7,
        "Why Kyoto-Sakyo Wins Under Charter KMDN-CAP-2027-01",
        [
            f"Combines {w['kyoto_demand']:,} FY2027 organic specimens against {w['kyoto_capacity']:,} in-house effective screening capacity ({w['kyoto_overflow']:,} overflow specimens) at a JPY {w['kyoto_net_spread_jpy']:,} mid-FY2027 net outsourcing spread.",
            f"Delivers JPY {w['avoided_spend_jpy_m']:.1f}M gross avoided outsourcing spend on JPY {w['capex_jpy_m']:.1f}M turnkey capital (JPY {250.0 - w['capex_jpy_m']:.1f}M below the JPY 250.0M ceiling).",
            f"Leads #2 Priority Yield site {w['runner_up']} ({w['runner_up_priority_yield']:.1f} yield; JPY {w['runner_up_avoided_spend_jpy_m']:.1f}M avoided on JPY {w['runner_up_capex_jpy_m']:.1f}M capex) and #2 gross spend site {w['gross_runner_up']} (JPY {w['gross_runner_up_avoided_spend_jpy_m']:.1f}M).",
            "No competing member laboratory clears Kyoto-Sakyo on either Priority Yield or gross FY2027 avoided outsourcing spend.",
        ],
        font_size=11.8,
    )

    top5_rows = [
        [r["rank"], r["lab_name"], f"{r['capex_jpy_m']:.1f}", f"{r['fy2027_avoided_spend_jpy_m']:.1f}", f"{r['priority_yield_jpy_m_per_100m']:.1f}", "AWARDED" if r["rank"] == 1 else "Not awarded"]
        for r in slate[:5]
    ]
    tbl_shape = sl1.shapes.add_table(6, 6, Inches(6.95), Inches(3.15), Inches(5.83), Inches(3.25))
    _style_table(tbl_shape.table, ["Rank", "Laboratory", "Capex (M)", "Avoided (M)", "Yield", "Decision"], top5_rows, [0.55, 1.55, 0.88, 0.98, 0.72, 1.15], highlight_row=1, font_size=9.5)

    # Slide 2: Full 11-Site Priority Ranking Chart
    sl2 = prs.slides.add_slide(blank)
    _add_header(sl2, "Full 11-Site FY2027 Procurement Ranking and Gross Spend Convergence", "Every site falls under the JPY 250.0M cap; Kyoto-Sakyo ranks #1 on both Priority Yield and gross avoided spend", 2)
    sl2.shapes.add_picture(io.BytesIO(_chart_ranking(figures)), Inches(0.55), Inches(1.15), width=Inches(12.2))
    _add_bullets(
        sl2, 0.55, 5.75, 12.2, 1.25,
        "Key Ranking Takeaways",
        [
            f"Top four sites (Kyoto-Sakyo {slate[0]['priority_yield_jpy_m_per_100m']:.1f}, Kobe-Chuo {slate[1]['priority_yield_jpy_m_per_100m']:.1f}, Osaka-Kita {slate[2]['priority_yield_jpy_m_per_100m']:.1f}, Nara-Kashihara {slate[3]['priority_yield_jpy_m_per_100m']:.1f}) separate cleanly from lower-overflow sites (min PY lead {w['single_step_min_yield_margin']:.2f} single-step; {w['cartesian_min_yield_margin']:.2f} joint multi-step).",
            f"Gross avoided spend converges identically on Kyoto-Sakyo (JPY {w['avoided_spend_jpy_m']:.1f}M vs #2 {w['gross_runner_up']} JPY {w['gross_runner_up_avoided_spend_jpy_m']:.1f}M, +JPY {w['gross_margin_jpy_m']:.1f}M lead; #3 {w['runner_up']} JPY {w['runner_up_avoided_spend_jpy_m']:.1f}M).",
        ],
        font_size=11.5,
    )

    # Slide 3: Step 1 Organic Demand Reconciliation
    sl3 = prs.slides.add_slide(blank)
    _add_header(sl3, "Organic FY2027 Demand: Transfer Closure and Shared-District Tier Routing", "Reconciling multi-hop courier relays, clinic mergers, and 54 district commitments cuts catchment conservation WAPE fourfold", 3)
    sl3.shapes.add_picture(io.BytesIO(_chart_step1_demand(figures)), Inches(0.55), Inches(1.2), width=Inches(6.5))
    _add_bullets(
        sl3, 7.25, 1.25, 5.55, 5.5,
        "Demand Reconciliation Findings",
        [
            f"Panel closure: aligning {ps['fullwidth_pref_rows']:,} full-width district/prefecture rows, deduplicating {ps['raw_intake_rows']:,} intake rows and {ps['raw_transfer_rows']:,} multi-hop courier legs ({len(ps['relay_hubs'])} relay hubs), and recovering {ps['legacy_clinic_rows']:,} consolidated legacy clinic records restores exact integer conservation across 576 district-months.",
            f"Constrained longitudinal ecological routing lowers district-month intake volume-weighted WAPE from {diag['s1_wape_proportional_pct']:.2f}% (proportional allocation) to {diag['s1_wape_golden_pct']:.2f}%.",
            f"Osaka-Kita baseline Tertiary Oncology share is {s1['Osaka_Kita_T1_share']:.4f} ({s1['Osaka_Kita_T1_pct']:.1f}%), producing FY2027 organic demand of {s1['Osaka_Kita_D27']:,} specimens (band {s1['Osaka_Kita_D27_band'][0]:,}-{s1['Osaka_Kita_D27_band'][1]:,}) across the 54 prefectural FY2027 commitments.",
            f"Toyonaka reaches {s1['Toyonaka_D27']:,} specimens (band {s1['Toyonaka_D27_band'][0]:,}-{s1['Toyonaka_D27_band'][1]:,}); Kyoto-Sakyo reaches {s1['Kyoto_Sakyo_D27']:,} specimens.",
            f"Proportional district allocation understates Kyoto-Sakyo oncology routing and promotes {routes['drop_S1']['winner']} ({routes['drop_S1']['winner_yield']:.1f}).",
        ],
        font_size=11.3,
    )

    # Slide 4: Step 2 Constant-Quality Tariff Inflation & Rebate Netting
    sl4 = prs.slides.add_slide(blank)
    _add_header(sl4, "Mid-FY2027 Net Outsourcing Spread: Rebate Netting and Transitive Indexing", "Netting monthly vendor rebate credits and eliminating promotional chain drift across 24 active and discontinued SKUs", 4)
    sl4.shapes.add_picture(io.BytesIO(_chart_step2_tariff(figures)), Inches(0.55), Inches(1.25), width=Inches(6.65))
    _add_bullets(
        sl4, 7.35, 1.25, 5.45, 5.5,
        "Commercial Tariff and Rebate Findings",
        [
            f"Accounting basis: netting {ps['rebate_credit_lines']:,} monthly vendor REBATE_CREDIT memos against gross invoices yields FY2026 YTD realized net spreads of JPY {s2['Kyoto_Sakyo_u26_ytd']:,.1f} (Kyoto-Sakyo) and JPY {s2['Kobe_Chuo_u26_ytd']:,.1f} (Kobe-Chuo).",
            f"24-month core circularity test (Apr 2024 to Apr 2026): on Kyoto-Sakyo, monthly chained Fisher drifts {diag['s2_circ_kyo_chained_fisher_pct']:.2f}% and chained Tornqvist drifts {diag['s2_circ_kyo_chained_tornqvist_pct']:.2f}% vs {diag['s2_circ_kyo_geks_pct']:.2f}% under GEKS-Fisher (11-lab consortium mean: {diag['s2_circ_mean_chained_fisher_pct']:.2f}% / {diag['s2_circ_mean_chained_tornqvist_pct']:.2f}% vs {diag['s2_circ_mean_geks_pct']:.2f}%).",
            f"Kyoto-Sakyo constant-quality annualized tariff growth is {s2['Kyoto_Sakyo_r_pct']:.2f}%/yr (band {s2['Kyoto_Sakyo_r_pct_band'][0]:.2f}%-{s2['Kyoto_Sakyo_r_pct_band'][1]:.2f}%), compounding over 14/12 yr to JPY {s2['Kyoto_Sakyo_u27']:,}/specimen (band JPY {s2['Kyoto_Sakyo_u27_band'][0]:,}-{s2['Kyoto_Sakyo_u27_band'][1]:,}); Kobe-Chuo compounds to JPY {s2['Kobe_Chuo_u27']:,}/specimen.",
            f"GEKS, CCDI, WTPD, Geary-Khamis, RYGEKS (window/mean splices), and YTD-weighted per-SKU log-OLS all stay within JPY {int(s2['variant_Kyoto_u27_range'][0]):,}-{int(s2['variant_Kyoto_u27_range'][1]):,}; skipping rebate netting or chaining bilaterally hands #1 to {routes['drop_S2']['winner']}.",
        ],
        font_size=11.1,
    )

    # Slide 5: Step 3 Imperfect-Assay Group Testing & Dorfman Capacity
    sl5 = prs.slides.add_slide(blank)
    _add_header(sl5, "FY2027 Effective Screening Capacity: Imperfect-Assay Pooled PCR Model", "Estimating individual positivity from Stage-1 variable-size pools (real age and clinical triage) for optimal Dorfman throughput", 5)
    sl5.shapes.add_picture(io.BytesIO(_chart_step3_capacity(figures)), Inches(0.55), Inches(1.25), width=Inches(6.5))
    _add_bullets(
        sl5, 7.25, 1.25, 5.55, 5.5,
        "Screening Throughput and Assay Closure Findings",
        [
            f"Joint individual-level imperfect-assay group-testing MLE across {ps['parquet_pool_count']:,} Stage-1 pools ({ps['parquet_specimen_rows']:,} specimens; monthly correlation r={ps['r_intakes_vs_screened']:.2f} with intakes) recovers Se = {s3['Assay_Se']:.4f} and Sp = {s3['Assay_Sp']:.4f} (band {s3['Assay_Sp_band'][0]:.4f}-{s3['Assay_Sp_band'][1]:.4f}).",
            f"Low-risk k=8 closure (mean ward acuity < 0.25, zero urgent flags, n={diag['s3_low_k8_n_pools']:,}): observed Stage-1 positivity {diag['s3_low_k8_obs']:.4f} aligns with imperfect-assay MLE ({diag['s3_low_k8_golden']:.4f}), refuting perfect-assay MLE ({diag['s3_low_k8_perfect']:.4f}) and pool-average cloglog GLM ({diag['s3_low_k8_cloglog']:.4f}).",
            f"Under risk-ordered two-stage Dorfman screening (max pool size 12), Sakai-Minami achieves {s3['Sakai_Minami_C27']:,} specimens/yr (band {s3['Sakai_Minami_C27_band'][0]:,}-{s3['Sakai_Minami_C27_band'][1]:,}) and Toyonaka achieves {s3['Toyonaka_C27']:,} (band {s3['Toyonaka_C27_band'][0]:,}-{s3['Toyonaka_C27_band'][1]:,}).",
            f"Homogeneous pooling ({s3['hurried_Sakai_C27']:,} at Sakai-Minami) or pool-average cloglog GLM ({s3['rigorous_Sakai_C27']:,}) understates risk-ordered capacity and falsely promotes {routes['drop_S3']['winner']} ({routes['drop_S3']['winner_yield']:.1f}).",
        ],
        font_size=11.2,
    )

    # Slide 6: Complete 11-Site Award Table & Governance Summary
    sl6 = prs.slides.add_slide(blank)
    _add_header(sl6, "Complete FY2027 Member Site Procurement Slate and Charter Governance", "All 11 sites reconciled to kansai_fy2027_lab_slate.csv; single flagship award locked within JPY 250.0M cap", 6)
    full_rows = [
        [r["rank"], r["lab_name"], f"{r['capex_jpy_m']:.1f}", f"{r['fy2027_organic_demand']:,}", f"{r['fy2027_effective_capacity']:,}", f"{r['fy2027_overflow_specimens']:,}", f"JPY {r['fy2027_net_spread_jpy']:,}", f"JPY {r['fy2027_avoided_spend_jpy_m']:.1f}M", f"{r['priority_yield_jpy_m_per_100m']:.1f}", r["award_status"]]
        for r in slate
    ]
    tbl6 = sl6.shapes.add_table(12, 10, Inches(0.45), Inches(1.15), Inches(12.43), Inches(4.55))
    _style_table(tbl6.table, ["#", "Laboratory", "Capex (M)", "Demand", "Capacity", "Overflow", "Net Spread", "Avoided Spend", "Yield", "Award"], full_rows, [0.42, 1.55, 0.90, 1.15, 1.15, 1.15, 1.25, 1.38, 0.88, 1.60], highlight_row=1, font_size=8.8)

    _add_bullets(
        sl6, 0.48, 5.82, 12.35, 1.22,
        "Charter Governance and Method Sensitivity Summary",
        [
            f"Alternative valid specifications across ecological routing (WLS/Huber/L1/EM/quarterly/odd-even/trailing-24m), constant-quality indexing (GEKS/CCDI/WTPD/GK/RYGEKS/per-SKU OLS), and imperfect-assay pooling (Logit/Probit/Cloglog/Hwang DP/strata) unanimously select {w['lab_name']}.",
            f"Conventional workflows omitting rebate netting, ecological routing, or imperfect-assay risk ordering fail internal data closure checks and misallocate capital to {routes['reflex']['winner']} or {routes['drop_S2']['winner']}.",
        ],
        font_size=10.5,
    )

    pptx_path = golden_dir / "kansai_fy2027_capital_brief.pptx"
    prs.save(str(pptx_path))
    postprocess.normalize_pptx(
        str(pptx_path),
        creator="Kenji Takahashi",
        last_by="Kenji Takahashi",
        created=PPTX_CREATED,
        modified=PPTX_MODIFIED,
        title="KMDN FY2027 Flagship Molecular-Assay Host Selection",
        company="Kansai Molecular Diagnostics and Biobank Consortium",
        revision=6,
        total_time=84,
    )
    return pptx_path


def build_deliverables_and_zips(figures, target_dir=None, out_dir=None):
    tdir = Path(target_dir) if target_dir is not None else (TASK_DIR / "target")
    odir = Path(out_dir) if out_dir is not None else TASK_DIR
    gdir = odir / "golden"
    gdir.mkdir(parents=True, exist_ok=True)

    csv_path = write_csv_deliverable(figures, gdir)
    pptx_path = write_pptx_deliverable(figures, gdir)

    postprocess.own_mtimes(str(tdir), TARGET_STAMPS)
    postprocess.zip_folder(str(tdir), str(odir / "target.zip"), prefix="target/", zone="Asia/Tokyo")

    postprocess.own_mtimes(str(gdir), {"kansai_fy2027_lab_slate.csv": GOLDEN_CSV_STAMP})
    postprocess.zip_folder(str(gdir), str(odir / "golden.zip"), prefix="", zone="Asia/Tokyo")

    print(f"deliver.py wrote {csv_path.name}, {pptx_path.name}, target.zip, and golden.zip in {odir}")
    return csv_path, pptx_path


if __name__ == "__main__":
    figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
    build_deliverables_and_zips(figs)
