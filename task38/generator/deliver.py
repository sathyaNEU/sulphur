#!/usr/bin/env python3
"""task38/generator/deliver.py: Build the two requested golden deliverables under task38/golden/
(Architecture v3, csv+pptx ONLY, zero workbook) strictly from generator/figures.json (and target/
for the Slide 4 turnover-weighted rate curve), polished for golden-realism and normalized via
postprocess.normalize_pptx and postprocess.own_mtimes:
  1. coralpay_npp_rule_selection_fy28.csv
  2. coralpay_risk_committee_deck_fy28.pptx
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
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import results as RES  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

# Corporate Australian financial-services palette (non-default, high legibility)
NAVY = RGBColor(0x0F, 0x29, 0x42)
TEAL = RGBColor(0x0D, 0x73, 0x77)
CORAL = RGBColor(0xD9, 0x5D, 0x39)
SLATE = RGBColor(0x47, 0x55, 0x69)
INK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BG_LIGHT = RGBColor(0xF5, 0xF8, 0xFB)
BG_TEAL = RGBColor(0xE6, 0xF4, 0xF1)
BG_CORAL = RGBColor(0xFD, 0xED, 0xE7)
LINE_GREY = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX_NAVY = "#0F2942"
HEX_TEAL = "#0D7377"
HEX_GOLD = "#C5892E"
HEX_CORAL = "#D95D39"
HEX_SLATE = "#64748B"
HEX_LIGHT = "#CBD5E1"


def _fig_to_clean_png(fig):
    """Render matplotlib figure to PNG bytes with zero Software/tEXt metadata chunks."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=220, facecolor="white", metadata={"Software": None})
    plt.close(fig)
    raw = buf.getvalue()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        return raw
    out = bytearray(raw[:8])
    i = 8
    while i + 8 <= len(raw):
        ln = int.from_bytes(raw[i : i + 4], "big")
        kind = raw[i + 4 : i + 8]
        chunk = raw[i : i + 12 + ln]
        if kind not in (b"tEXt", b"iTXt", b"zTXt"):
            out.extend(chunk)
        i += 12 + ln
    return bytes(out)


def _write_golden_csv(golden_dir, fig):
    path = os.path.join(golden_dir, WD.GOLDEN_FILES["csv"])
    fields = [
        "rule_name",
        "disruption_rank",
        "est_annual_alerts",
        "l1_persistent_mule_aud_m",
        "l2_endpoint_scam_aud_m",
        "l3_disputed_transfer_aud_m",
        "total_projected_outflows_aud_m",
        "safeguarding_ceiling_aud_m",
        "headroom_aud_m",
        "qualifies_under_ceiling",
        "selection_status",
    ]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for row in fig["rule_table"]:
            w.writerow({
                "rule_name": row["rule_name"],
                "disruption_rank": row["disruption_rank"],
                "est_annual_alerts": row["est_annual_alerts"],
                "l1_persistent_mule_aud_m": f"{row['l1_persistent_mule_aud_m']:.2f}",
                "l2_endpoint_scam_aud_m": f"{row['l2_endpoint_scam_aud_m']:.2f}",
                "l3_disputed_transfer_aud_m": f"{row['l3_disputed_transfer_aud_m']:.2f}",
                "total_projected_outflows_aud_m": f"{row['total_projected_outflows_aud_m']:.2f}",
                "safeguarding_ceiling_aud_m": f"{row['safeguarding_ceiling_aud_m']:.2f}",
                "headroom_aud_m": f"{row['headroom_aud_m']:.2f}",
                "qualifies_under_ceiling": row["qualifies_under_ceiling"],
                "selection_status": row["selection_status"],
            })
    return path


def _chart_slide1_overview(fig):
    """Stacked bar chart comparing all four rules (L1 + L2 + L3) against AUD 50.00 M ceiling."""
    rules = WD.RULES
    l1 = np.array([fig["step1_golden"][r] for r in rules])
    l2 = np.array([fig["step2_golden"][r] for r in rules])
    l3 = np.array([fig["step3_golden"][r] for r in rules])
    tots = np.array([fig["combine_totals"][r] for r in rules])
    x = np.arange(len(rules))

    f, ax = plt.subplots(figsize=(6.9, 4.35))
    w = 0.54
    ax.bar(x, l1, w, label="Layer 1: Persistent Mule Wallets (MMPP)", color=HEX_NAVY)
    ax.bar(x, l2, w, bottom=l1, label="Layer 2: Compromised-Endpoint Scams (TWFE)", color=HEX_TEAL)
    ax.bar(x, l3, w, bottom=l1 + l2, label="Layer 3: Disputed ATO & APP Scams (MLE)", color=HEX_GOLD)

    ax.bar([2], [tots[2]], w + 0.04, fill=False, edgecolor=HEX_TEAL, linewidth=2.4, zorder=5)

    ax.axhline(50.0, color=HEX_CORAL, linestyle="--", linewidth=2.0, zorder=6)
    ax.text(3.48, 51.6, "Ceiling: AUD 50.00 M", color=HEX_CORAL, fontsize=9.0, fontweight="bold", ha="right")

    for i, tot in enumerate(tots):
        tag = "ADOPT" if rules[i] == "Rule B" else ("BREACH" if tot >= 50.0 else "HIGHER FRICTION")
        col = HEX_TEAL if rules[i] == "Rule B" else (HEX_CORAL if tot >= 50.0 else HEX_SLATE)
        if rules[i] == "Rule B":
            ax.text(
                i, tot + 0.9, f"AUD {tot:.2f} M (ADOPT)", ha="center", va="bottom",
                fontsize=8.4, fontweight="bold", color=col,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2, "alpha": 0.92}, zorder=7,
            )
        else:
            ax.text(
                i, tot + 1.4, f"AUD {tot:.2f} M\n({tag})", ha="center", va="bottom",
                fontsize=8.5, fontweight="bold", color=col,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"{r}\n({WD.RULE_META[r]['est_annual_alerts']:,} alerts)" for r in rules], fontsize=8.8
    )
    ax.set_ylabel("Projected FY2027/28 Unmitigated Outflows (AUD M)", fontsize=9.4, color=HEX_NAVY)
    ax.set_ylim(0, 74)
    ax.set_title("Projected FY2027/28 Illicit Outflows by Candidate Monitoring Rule", fontsize=10.6, fontweight="bold", color=HEX_NAVY, pad=10)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=7.8)
    ax.grid(axis="y", linestyle=":", alpha=0.45, color=HEX_SLATE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    f.tight_layout()
    return _fig_to_clean_png(f)


def _chart_slide2_step1(fig):
    """Dual-panel Step 1 chart: rail mule occupancy (Raw/Voronoi vs MMPP) and Rule L1 comparison."""
    f, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.9, 4.95), gridspec_kw={"height_ratios": [1.05, 1.0]})
    rails = WD.RAILS
    r_lbls = [WD.RAIL_LABELS[r] for r in rails]
    x = np.arange(len(rails))
    raw_p = [fig["step1_detail"]["rails"][r]["pi1_raw_pct"] for r in rails]
    vor_p = [fig["step1_detail"]["rails"][r]["pi1_voronoi_pct"] for r in rails]
    mmpp_p = [fig["step1_detail"]["rails"][r]["pi1_mmpp_pct"] for r in rails]

    bw = 0.25
    ax1.bar(x - bw, raw_p, bw, label="Raw Review Share", color=HEX_LIGHT, edgecolor=HEX_SLATE, linewidth=0.6)
    ax1.bar(x, vor_p, bw, label="Voronoi Half-Intervals", color=HEX_CORAL, alpha=0.85)
    ax1.bar(x + bw, mmpp_p, bw, label="2-State MMPP MLE (Golden)", color=HEX_NAVY)
    for i in range(len(rails)):
        ax1.text(x[i] + bw, mmpp_p[i] + 0.8, f"{mmpp_p[i]:.1f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=HEX_NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(r_lbls, fontsize=8.5)
    ax1.set_ylabel("Active Mule Share (%)", fontsize=8.8, color=HEX_NAVY)
    ax1.set_ylim(0, 38)
    ax1.set_title("State-Dependent Review Rates Overstate Retail Rails and Understate Sleeper Rails", fontsize=9.7, fontweight="bold", color=HEX_NAVY)
    ax1.legend(loc="upper center", ncol=3, frameon=False, fontsize=7.7)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    rules = WD.RULES
    xr = np.arange(len(rules))
    g1 = [fig["step1_golden"][r] for r in rules]
    vor1 = [fig["step1_detail"]["shortcuts"]["voronoi_locf"][r] for r in rules]
    ct1 = [fig["step1_detail"]["shortcuts"]["ctmc_noninformative"][r] for r in rules]
    ax2.bar(xr - bw, g1, bw, label="MMPP Golden", color=HEX_NAVY)
    ax2.bar(xr, vor1, bw, label="Voronoi Half-Intervals", color=HEX_CORAL, alpha=0.85)
    ax2.bar(xr + bw, ct1, bw, label="Non-Informative CTMC", color=HEX_GOLD, alpha=0.85)
    for i in range(len(rules)):
        ax2.text(xr[i] - bw, g1[i] + 0.5, f"{g1[i]:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=HEX_NAVY)
    ax2.set_xticks(xr)
    ax2.set_xticklabels(rules, fontsize=8.5)
    ax2.set_ylabel("FY2027/28 L1 Outflow (AUD M)", fontsize=8.8, color=HEX_NAVY)
    ax2.set_ylim(0, 29.5)
    ax2.set_title(
        f"Rule A L1 Jumps From AUD {vor1[1]:.2f} M (Voronoi) to AUD {g1[1]:.2f} M (MMPP)",
        fontsize=9.7, fontweight="bold", color=HEX_NAVY,
    )
    ax2.legend(loc="upper right", ncol=3, frameon=False, fontsize=7.5)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    f.tight_layout(h_pad=1.4)
    return _fig_to_clean_png(f)


def _chart_slide3_step2(fig):
    """Dual-panel Step 2 chart: within-endpoint 10-bin inter-audit drift curve + Rule L2 comparison."""
    f, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.9, 4.95), gridspec_kw={"height_ratios": [1.08, 1.0]})

    prog_x = np.concatenate([np.linspace(0.05, 0.95, 10), [1.0]])
    rail_styles = [
        ("qr_merchant", "QR Merchant", HEX_CORAL, "o"),
        ("payid_p2p", "PayID P2P", HEX_NAVY, "s"),
        ("outbound_remit", "Outbound Remit", HEX_TEAL, "^"),
        ("gig_payout", "Gig Payout", HEX_GOLD, "D"),
    ]
    for r, lbl, col, mk in rail_styles:
        rd = fig["step2_detail"]["rails"][r]
        s_peak = rd["s_aud_bar_aud"]
        vals = [s_peak + b for b in rd["beta_10bin_aud"]] + [s_peak]
        ax1.plot(prog_x, vals, color=col, linewidth=2.0, marker=mk, markersize=4.0, label=lbl)

    ax1.axvline(1.0, color=HEX_SLATE, linestyle="--", linewidth=1.1)
    ax1.text(0.98, 3450, "Pre-Remediation\nAudit Peak", ha="right", va="top", fontsize=7.5, color=HEX_SLATE, fontweight="bold")
    ax1.set_xlabel("Inter-Audit Cycle Progress (0 = Week After Audit Reset, 1 = Next Audit Peak)", fontsize=8.4, color=HEX_NAVY)
    ax1.set_ylabel("Weekly Scam Rate (AUD/wk)", fontsize=8.6, color=HEX_NAVY)
    ax1.set_xlim(-0.02, 1.05)
    ax1.set_ylim(0, 3650)
    ax1.set_title("Within-Endpoint TWFE Inter-Audit Drift Profile by NPP Rail", fontsize=9.4, fontweight="bold", color=HEX_NAVY)
    ax1.legend(loc="upper left", ncol=2, frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=7.4)
    ax1.grid(linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    rules = WD.RULES
    xr = np.arange(len(rules))
    bw = 0.26
    g2 = [fig["step2_golden"][r] for r in rules]
    ols2 = [fig["step2_detail"]["shortcuts"]["rigorous_audit_ols"][r] for r in rules]
    dir2 = [fig["step2_detail"]["shortcuts"]["direct_audit_mean"][r] for r in rules]
    ax2.bar(xr - bw, g2, bw, label="TWFE Reset-Drift (Golden)", color=HEX_NAVY)
    ax2.bar(xr, ols2, bw, label="Audit-Trained OLS", color=HEX_CORAL, alpha=0.85)
    ax2.bar(xr + bw, dir2, bw, label="Raw Audit-Week Mean", color=HEX_LIGHT, edgecolor=HEX_SLATE, linewidth=0.6)
    for i in range(len(rules)):
        ax2.text(xr[i] - bw, g2[i] + 0.7, f"{g2[i]:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=HEX_NAVY)
    ax2.set_xticks(xr)
    ax2.set_xticklabels(rules, fontsize=8.5)
    ax2.set_ylabel("FY2027/28 L2 Outflow (AUD M)", fontsize=8.6, color=HEX_NAVY)
    ax2.set_ylim(0, 44)
    ax2.set_title(
        f"Audit-Peak Bias Inflates Rule B L2: AUD {g2[2]:.2f} M (TWFE) vs {ols2[2]:.2f} M (OLS)",
        fontsize=9.3, fontweight="bold", color=HEX_NAVY,
    )
    ax2.legend(loc="upper right", ncol=3, frameon=False, fontsize=7.4)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    f.tight_layout(h_pad=1.4)
    return _fig_to_clean_png(f)


def _chart_slide4_step3(fig, d3):
    """Dual-panel Step 3 chart: turnover-normalized claim rate vs legacy SMS share + ATO/APP mix."""
    f, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.9, 4.95), gridspec_kw={"height_ratios": [1.08, 1.0]})

    rail_styles = [
        ("qr_merchant", "QR Merchant (APP-dominated)", HEX_CORAL, "o"),
        ("payid_p2p", "PayID P2P (APP-dominated)", HEX_GOLD, "s"),
        ("outbound_remit", "Outbound Remit (ATO-dominated)", HEX_NAVY, "^"),
        ("gig_payout", "Gig Payout (ATO-dominated)", HEX_TEAL, "D"),
    ]
    bins = np.array([-0.01, 1e-6, 0.25, 0.45, 0.65, 0.82, 1.01])
    for r, lbl, col, mk in rail_styles:
        V = d3[r]["V_iq"].ravel()
        x = d3[r]["x_iq"].ravel()
        y = d3[r]["y_tot"].ravel()
        bx, br = [], []
        for i in range(len(bins) - 1):
            m = (x > bins[i]) & (x <= bins[i + 1])
            if np.sum(m) >= 50:
                bx.append(float(np.sum(V[m] * x[m]) / np.sum(V[m])))
                br.append(float(np.sum(y[m]) / np.sum(V[m])) * 1e4)
        ax1.plot(bx, br, color=col, linewidth=2.0, marker=mk, markersize=4.2, label=lbl)

    ax1.axvline(0.0, color=HEX_SLATE, linestyle=":", linewidth=1.0)
    ax1.set_xlabel("Legacy SMS-OTP Session Share x (0 = Full Hardware Passkey)", fontsize=8.4, color=HEX_NAVY)
    ax1.set_ylabel("Disputed Rate (bps of Turnover)", fontsize=8.5, color=HEX_NAVY)
    ax1.set_xlim(-0.04, 0.96)
    ax1.set_ylim(0, 68)
    ax1.set_title("Turnover-Normalized Claim Rate at x=0 Exposes Misreported Retail APP Scams", fontsize=9.5, fontweight="bold", color=HEX_NAVY)
    ax1.legend(loc="upper left", ncol=2, frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=7.1)
    ax1.grid(linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    rails = WD.RAILS
    xr = np.arange(len(rails))
    bw = 0.26
    est_ato = [fig["step3_detail"]["rails"][r]["est_ato_fy28_aud_m"] for r in rails]
    est_scam = [fig["step3_detail"]["rails"][r]["est_scam_fy28_aud_m"] for r in rails]
    rep_ato = [fig["step3_detail"]["rails"][r]["rep_ato_fy28_aud_m"] for r in rails]
    ax2.bar(xr - bw, est_ato, bw, label="Deconvolved True ATO", color=HEX_NAVY)
    ax2.bar(xr, est_scam, bw, label="Deconvolved True APP Scam", color=HEX_TEAL)
    ax2.bar(xr + bw, rep_ato, bw, label="Intake-Reported ATO", color=HEX_CORAL, alpha=0.78)
    for i in range(len(rails)):
        ax2.text(xr[i], est_scam[i] + 0.35, f"{est_scam[i]:.1f}", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=HEX_TEAL)
    ax2.set_xticks(xr)
    ax2.set_xticklabels([WD.RAIL_LABELS[r] for r in rails], fontsize=8.5)
    ax2.set_ylabel("FY2027/28 Baseline (AUD M)", fontsize=8.6, color=HEX_NAVY)
    ax2.set_ylim(0, 15.2)
    ax2.set_title("Retail Rails Are 92%+ APP Scam Despite 84% to 85% ATO Intake Tags", fontsize=9.6, fontweight="bold", color=HEX_NAVY)
    ax2.legend(loc="upper right", ncol=3, frameon=False, fontsize=7.3)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    f.tight_layout(h_pad=1.4)
    return _fig_to_clean_png(f)


def _chart_slide5_variants(fig):
    """64-variant Cartesian total-outflow ranges + 6 forcing perturbations vs AUD 50.00 M ceiling."""
    f, ax = plt.subplots(figsize=(6.9, 4.8))
    rules = WD.RULES
    y = np.arange(len(rules))

    v1s = list(fig["step1_detail"]["variants"].values())
    v2s = [fig["step2_detail"]["variants"][k] for k in ("twfe_10bin", "twfe_poly2", "anchor_benign_twfe", "twfe_2yr")]
    v3s = list(fig["step3_detail"]["variants"].values())
    lo, hi, g = [], [], []
    for r in rules:
        vals = [a[r] + b[r] + c[r] for a in v1s for b in v2s for c in v3s]
        lo.append(min(vals))
        hi.append(max(vals))
        g.append(fig["combine_totals"][r])

    ax.axvline(50.0, color=HEX_CORAL, linestyle="--", linewidth=2.2, zorder=5)
    ax.text(
        51.0, 1.50, "Safeguarding Ceiling\nAUD 50.00 M", color=HEX_CORAL,
        fontsize=8.8, fontweight="bold", va="center", ha="left",
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2, "alpha": 0.9},
    )

    for i, r in enumerate(rules):
        col = HEX_TEAL if r == "Rule B" else (HEX_CORAL if g[i] >= 50.0 else HEX_SLATE)
        ax.hlines(i, lo[i], hi[i], color=col, linewidth=7.5, alpha=0.35, zorder=3)
        ax.scatter([g[i]], [i], s=110, color=col, edgecolor="white", linewidth=1.3, zorder=6)
        if r == "Rule B":
            ax.text(lo[i] - 1.1, i, f"{g[i]:.2f} M  [{lo[i]:.2f} to {hi[i]:.2f}]", va="center", ha="right", fontsize=8.5, fontweight="bold", color=col)
        else:
            ax.text(hi[i] + 1.0, i, f"{g[i]:.2f} M  [{lo[i]:.2f} to {hi[i]:.2f}]", va="center", ha="left", fontsize=8.5, fontweight="bold", color=col)

    rb_perts = [p["rule_b_total"] for p in fig["robustness"]["perturbations"]]
    ax.scatter(
        rb_perts, [2.30] * len(rb_perts), s=38, marker="D", color=HEX_GOLD,
        edgecolor=HEX_NAVY, linewidth=0.5, label="Rule B +/-20% Layer Perturbations (6/6 < 50 M)", zorder=7,
    )

    ax.set_yticks(y)
    ax.set_yticklabels(rules, fontsize=9.4, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(18, 76)
    ax.set_ylim(3.55, -0.55)
    ax.set_xlabel("Projected FY2027/28 Total Unmitigated Illicit Outflows (AUD M)", fontsize=9.2, color=HEX_NAVY)
    ax.set_title("64/64 Model Variants and 6/6 +/-20% Layer Perturbations Select Rule B", fontsize=10.2, fontweight="bold", color=HEX_NAVY)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=7.8)
    ax.grid(axis="x", linestyle=":", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    f.tight_layout()
    return _fig_to_clean_png(f)


def _add_chrome(slide, prs, eyebrow, title_text, slide_num, total_slides=7):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.07))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    eb = slide.shapes.add_textbox(Inches(0.5), Inches(0.14), Inches(11.0), Inches(0.24))
    tf_e = eb.text_frame
    tf_e.margin_left = tf_e.margin_top = tf_e.margin_right = tf_e.margin_bottom = 0
    p_e = tf_e.paragraphs[0]
    p_e.alignment = PP_ALIGN.LEFT
    r_e = p_e.add_run()
    r_e.text = eyebrow.upper()
    r_e.font.name = "Calibri"
    r_e.font.size = Pt(8.8)
    r_e.font.bold = True
    r_e.font.color.rgb = TEAL

    title_shape = slide.shapes.title
    if title_shape is not None:
        title_shape.left = Inches(0.5)
        title_shape.top = Inches(0.36)
        title_shape.width = Inches(12.33)
        title_shape.height = Inches(0.68)
        tf = title_shape.text_frame
        tf.clear()
    else:
        tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.36), Inches(12.33), Inches(0.68))
        tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = title_text
    r.font.name = "Calibri"
    r.font.size = Pt(15.6)
    r.font.bold = True
    r.font.color.rgb = NAVY

    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.06), Inches(12.33), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = LINE_GREY
    div.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.5), Inches(7.06), Inches(10.8), Inches(0.28))
    tf_f = ft.text_frame
    tf_f.margin_left = tf_f.margin_top = tf_f.margin_right = tf_f.margin_bottom = 0
    p_f = tf_f.paragraphs[0]
    p_f.alignment = PP_ALIGN.LEFT
    r_f = p_f.add_run()
    r_f.text = "CoralPay Instant Clearing Pty Ltd | FY2027/28 NPP Real-Time AML Monitoring Selection | Source: Closed FY2024/25 to FY2026/27 Archives (as of 30 June 2027), Minute CP-RC-FY28-04"
    r_f.font.name = "Calibri"
    r_f.font.size = Pt(8.0)
    r_f.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.06), Inches(1.23), Inches(0.28))
    tf_p = pg.text_frame
    tf_p.margin_left = tf_p.margin_top = tf_p.margin_right = tf_p.margin_bottom = 0
    p_p = tf_p.paragraphs[0]
    p_p.alignment = PP_ALIGN.RIGHT
    r_p = p_p.add_run()
    r_p.text = f"{slide_num} / {total_slides}"
    r_p.font.name = "Calibri"
    r_p.font.size = Pt(8.5)
    r_p.font.bold = True
    r_p.font.color.rgb = SLATE


def _add_table(slide, left, top, width, height, headers, rows, col_widths, font_size=8.6, hi_row=None, right_cols=None):
    right_cols = right_cols or set()
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.margin_left = Inches(0.06)
        cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.04)
        cell.margin_bottom = Inches(0.04)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if ci in right_cols else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = str(h)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for ri, row in enumerate(rows):
        is_hi = (hi_row is not None and ri == hi_row)
        bg = BG_TEAL if is_hi else (BG_LIGHT if ri % 2 == 1 else WHITE)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.035)
            cell.margin_bottom = Inches(0.035)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if ci in right_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.bold = is_hi or (ci == 0)
            r.font.color.rgb = TEAL if (is_hi and ci in (0, len(row) - 1)) else INK
    return tbl


def _add_callout_box(slide, left, top, width, height, title, bullets, bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=9.0):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = bg_color
    box.line.color.rgb = border_color
    box.line.width = Pt(1.0)
    box.shadow.inherit = False
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    p0.space_after = Pt(4.5)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(font_size + 1.0)
    r0.font.bold = True
    r0.font.color.rgb = title_color

    for b in bullets:
        pb = tf.add_paragraph()
        pb.alignment = PP_ALIGN.LEFT
        pb.space_after = Pt(4.0)
        rb = pb.add_run()
        rb.text = b
        rb.font.name = "Calibri"
        rb.font.size = Pt(font_size)
        rb.font.color.rgb = INK


def _write_golden_pptx(golden_dir, fig, d3):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[5]

    tot = fig["combine_totals"]
    hr = fig["combine_headroom"]
    g1 = fig["step1_golden"]
    g2 = fig["step2_golden"]
    g3 = fig["step3_golden"]
    b1 = fig["bands"]["step1"]
    b2 = fig["bands"]["step2"]
    b3 = fig["bands"]["step3"]
    fal = fig["falsification"]
    rob = fig["robustness"]
    rt = fig["routes"]
    ctrl = fig["controls"]

    # --- SLIDE 1: Committed Recommendation and Option Comparison ---
    s1 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s1, prs,
        "Board Risk Committee Decision | CP-RC-FY28-04",
        f"Adopt Rule B (AUD {tot['Rule B']:.2f} M < AUD 50.00 M) as CoralPay's Lowest-Friction FY2027/28 Monitoring Rule",
        1,
    )
    _add_callout_box(
        s1, 0.5, 1.18, 12.33, 0.80,
        "Board Risk Committee Call: Adopt Rule B (33,500 est. annual alerts); reject Keep Current and Rule A; avoid Rule C and emergency throttle",
        [
            f"Rule B projects AUD {tot['Rule B']:.2f} M in FY2027/28 unmitigated illicit outflows (AUD {hr['Rule B']:.2f} M below the AUD 50.00 M safeguarding ceiling). Keep Current (AUD {tot['Keep Current']:.2f} M) and Rule A (AUD {tot['Rule A']:.2f} M) breach the ceiling, while Rule C (AUD {tot['Rule C']:.2f} M) adds 12,700 unnecessary annual alerts.",
        ],
        bg_color=BG_TEAL, border_color=TEAL, title_color=NAVY, font_size=9.1,
    )
    img1 = _chart_slide1_overview(fig)
    s1.shapes.add_picture(io.BytesIO(img1), Inches(0.45), Inches(2.08), width=Inches(7.05))

    rows1 = [
        [
            r["rule_name"],
            f"{r['est_annual_alerts']:,}",
            f"{r['l1_persistent_mule_aud_m']:.2f}",
            f"{r['l2_endpoint_scam_aud_m']:.2f}",
            f"{r['l3_disputed_transfer_aud_m']:.2f}",
            f"{r['total_projected_outflows_aud_m']:.2f}",
            "ADOPT" if r["selection_status"] == "RECOMMENDED" else ("BREACH" if r["qualifies_under_ceiling"] == "NO" else "EXCESS FRICTION"),
        ]
        for r in fig["rule_table"]
    ]
    _add_table(
        s1, 7.62, 2.15, 5.20, 2.15,
        ["Option", "Alerts", "L1", "L2", "L3", "Total", "Verdict"],
        rows1, [1.05, 0.62, 0.55, 0.55, 0.55, 0.63, 1.25],
        font_size=8.4, hi_row=2, right_cols={1, 2, 3, 4, 5},
    )
    _add_callout_box(
        s1, 7.62, 4.46, 5.20, 2.40,
        "Why Three Independent Layers Drive Rule B",
        [
            f"1. Persistent mule wallets (L1, AUD {g1['Rule B']:.2f} M): 2-state MMPP corrects state-dependent pKYC review rates, lifting Rule A to AUD {g1['Rule A']:.2f} M.",
            f"2. Compromised endpoints (L2, AUD {g2['Rule B']:.2f} M): Within-endpoint TWFE removes pre-remediation audit peak bias, cutting Rule B from AUD {fig['step2_detail']['shortcuts']['rigorous_audit_ols']['Rule B']:.2f} M.",
            f"3. Disputed ATO and APP scams (L3, AUD {g3['Rule B']:.2f} M): Legacy-SMS turnover deconvolution exposes retail APP scams, lifting Keep Current to AUD {g3['Keep Current']:.2f} M.",
        ],
        bg_color=BG_LIGHT, border_color=LINE_GREY, title_color=NAVY, font_size=8.6,
    )

    # --- SLIDE 2: Independent Step 1 (MMPP Persistent Mule Wallets) ---
    s2 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s2, prs,
        "Independent Step 1 | Persistent Mule-Wallet Illicit Outflows",
        f"State-Dependent pKYC Reviews Reverse Occupancy, Lifting Rule A L1 to AUD {g1['Rule A']:.2f} M",
        2,
    )
    img2 = _chart_slide2_step1(fig)
    s2.shapes.add_picture(io.BytesIO(img2), Inches(0.45), Inches(1.18), width=Inches(7.05))

    rows2 = []
    for r in WD.RAILS:
        rd = fig["step1_detail"]["rails"][r]
        rows2.append([
            WD.RAIL_LABELS[r],
            f"{rd['nu_ratio']:.2f}x",
            f"{rd['pi1_raw_pct']:.1f}%",
            f"{rd['pi1_mmpp_pct']:.2f}%",
            f"{rd['unmitigated_fy28_aud_m']:.2f}",
        ])
    _add_table(
        s2, 7.62, 1.24, 5.20, 2.05,
        ["NPP Rail", "nu1/nu0", "Raw %", "MMPP %", "FY28 Base (M)"],
        rows2, [1.55, 0.72, 0.78, 0.90, 1.25],
        font_size=8.4, right_cols={1, 2, 3, 4},
    )
    s1s = fig["step1_detail"]["shortcuts"]
    _add_callout_box(
        s2, 7.62, 3.45, 5.20, 3.42,
        "Step 1 Estimation and Archive Verification (F1)",
        [
            f"Archive scope: {ctrl['registry_active_wallets']:,} active FY25-FY27 wallets ({ctrl['registry_closed_pre_fy25']:,} pre-FY25 closed excluded) and {ctrl['reviews_unique_rows']:,} unique pKYC reviews ({ctrl['reviews_duplicates_removed']:,} duplicates removed).",
            f"Arrival-rate reversal (F1): Truncation-free 90-day next-review contrast (QR Merchant minus Outbound Remittance) is {fal['F1_obs']:.4f} observed vs {fal['F1_gold']:.4f} MMPP and 0.0000 under Voronoi/LOCF/CTMC.",
            f"Step 1 FY2027/28 L1 outflows (AUD M): Keep Current {g1['Keep Current']:.2f} ({b1['Keep Current'][0]:.2f} to {b1['Keep Current'][1]:.2f}), Rule A {g1['Rule A']:.2f} ({b1['Rule A'][0]:.2f} to {b1['Rule A'][1]:.2f}), Rule B {g1['Rule B']:.2f} ({b1['Rule B'][0]:.2f} to {b1['Rule B'][1]:.2f}), Rule C {g1['Rule C']:.2f} ({b1['Rule C'][0]:.2f} to {b1['Rule C'][1]:.2f}).",
            f"Shortcut impact: Voronoi half-intervals drop Rule A to AUD {s1s['voronoi_locf']['Rule A']:.2f} M and inflate Rule B to AUD {s1s['voronoi_locf']['Rule B']:.2f} M, falsely qualifying Rule A.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.5,
    )

    # --- SLIDE 3: Independent Step 2 (Compromised-Endpoint Scam Outflows) ---
    s3 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s3, prs,
        "Independent Step 2 | Compromised-Endpoint Scam Outflows",
        f"Within-Endpoint TWFE Removes Audit-Peak Bias, Placing Rule B L2 at AUD {g2['Rule B']:.2f} M",
        3,
    )
    img3 = _chart_slide3_step2(fig)
    s3.shapes.add_picture(io.BytesIO(img3), Inches(0.45), Inches(1.18), width=Inches(7.05))

    rows3 = []
    for r in WD.RAILS:
        rd = fig["step2_detail"]["rails"][r]
        rows3.append([
            WD.RAIL_LABELS[r],
            f"{rd['s_aud_bar_aud']:,.0f}",
            f"{rd['s_wk_aud']:,.0f}",
            f"{rd['peak_to_cont_ratio']:.2f}x",
            f"{rd['unmitigated_fy28_aud_m']:.2f}",
        ])
    _add_table(
        s3, 7.62, 1.24, 5.20, 2.05,
        ["NPP Rail", "Audit Peak", "Cont. Wk", "Ratio", "FY28 Base (M)"],
        rows3, [1.50, 0.90, 0.90, 0.68, 1.22],
        font_size=8.3, right_cols={1, 2, 3, 4},
    )
    s2s = fig["step2_detail"]["shortcuts"]
    s2_qr = fig["step2_detail"]["rails"]["qr_merchant"]
    s2_p2 = fig["step2_detail"]["rails"]["payid_p2p"]
    _add_callout_box(
        s3, 7.62, 3.45, 5.20, 3.42,
        "Step 2 Reset-Drift Deconvolution and Archive Check (F2)",
        [
            f"Archive scope: {ctrl['active_endpoints_total']} active commercial endpoints x {ctrl['weeks_per_endpoint']} weeks ({ctrl['claims_unique_rows']:,} unique weekly ledgers; {ctrl['audits_unique_rows']:,} unique forensic security audits).",
            f"Within-endpoint reset drop (F2): Immediate net-of-week drop U_(t+1) - U_t after audits averages {fal['F2_obs_drop_aud']:,.1f} AUD/wk across PayID P2P and QR Merchant (TWFE {fal['F2_gold_drop_aud']:,.1f} vs 0.0 AUD/wk static), while pooled diffs ({s2_p2['pooled_u_diff']:+.1f} and {s2_qr['pooled_u_diff']:+.1f} AUD/wk) and billing disputes stay flat.",
            f"Step 2 FY2027/28 L2 outflows (AUD M): Keep Current {g2['Keep Current']:.2f} ({b2['Keep Current'][0]:.2f} to {b2['Keep Current'][1]:.2f}), Rule A {g2['Rule A']:.2f} ({b2['Rule A'][0]:.2f} to {b2['Rule A'][1]:.2f}), Rule B {g2['Rule B']:.2f} ({b2['Rule B'][0]:.2f} to {b2['Rule B'][1]:.2f}), Rule C {g2['Rule C']:.2f} ({b2['Rule C'][0]:.2f} to {b2['Rule C'][1]:.2f}).",
            f"Shortcut impact: Audit-trained OLS inflates Rule B to AUD {s2s['rigorous_audit_ols']['Rule B']:.2f} M, forcing escalation to Rule C.",
        ],
        bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=8.4,
    )

    # --- SLIDE 4: Independent Step 3 (Disputed Transfer ATO vs APP Scams) ---
    s4 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s4, prs,
        "Independent Step 3 | Disputed Instant-Transfer ATO and APP Scam Outflows",
        f"Passkey Deconvolution Cuts Rule B L3 to AUD {g3['Rule B']:.2f} M and Lifts Keep Current to AUD {g3['Keep Current']:.2f} M",
        4,
    )
    img4 = _chart_slide4_step3(fig, d3)
    s4.shapes.add_picture(io.BytesIO(img4), Inches(0.45), Inches(1.18), width=Inches(7.05))

    rows4 = []
    for r in WD.RAILS:
        rd = fig["step3_detail"]["rails"][r]
        rows4.append([
            WD.RAIL_LABELS[r],
            f"{rd['rep_ato_share_pct']:.1f}%",
            f"{rd['est_ato_share_pct']:.1f}%",
            f"{rd['est_ato_fy28_aud_m']:.2f}",
            f"{rd['est_scam_fy28_aud_m']:.2f}",
        ])
    _add_table(
        s4, 7.62, 1.24, 5.20, 2.05,
        ["NPP Rail", "Rep ATO", "True ATO", "ATO (M)", "APP (M)"],
        rows4, [1.58, 0.85, 0.88, 0.92, 0.97],
        font_size=8.3, right_cols={1, 2, 3, 4},
    )
    s3s = fig["step3_detail"]["shortcuts"]
    _add_callout_box(
        s4, 7.62, 3.45, 5.20, 3.42,
        "Step 3 Additive-Intensity Deconvolution and Archive Check (F3)",
        [
            f"Archive scope: {ctrl['active_accounts_total']:,} clearing accounts x {ctrl['quarters_per_account']} quarters ({ctrl['posture_unique_rows']:,} unique auth-posture rows joined to {ctrl['disputes_unique_rows']:,} unique disputed transfer claims).",
            f"Zero-SMS persistence (F3): Turnover-normalized reported-ATO claim rate at zero legacy SMS share equals {fal['F3_obs_ratio']:.4f} of the high-SMS rate across PayID P2P and QR Merchant (golden {fal['F3_gold_ratio']:.4f} vs 0.0000 under literal intake tags), even though raw corr(x, y) is negative on every rail.",
            f"Step 3 FY2027/28 L3 outflows (AUD M): Keep Current {g3['Keep Current']:.2f} ({b3['Keep Current'][0]:.2f} to {b3['Keep Current'][1]:.2f}), Rule A {g3['Rule A']:.2f} ({b3['Rule A'][0]:.2f} to {b3['Rule A'][1]:.2f}), Rule B {g3['Rule B']:.2f} ({b3['Rule B'][0]:.2f} to {b3['Rule B'][1]:.2f}), Rule C {g3['Rule C']:.2f} ({b3['Rule C'][0]:.2f} to {b3['Rule C'][1]:.2f}).",
            f"Shortcut impact: Literal intake tags drop Keep Current to AUD {s3s['rigorous_intake_trend']['Keep Current']:.2f} M and lift Rule B to AUD {s3s['rigorous_intake_trend']['Rule B']:.2f} M, falsely qualifying Keep Current.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.3,
    )

    # --- SLIDE 5: Falsification and 64-Variant Sensitivity ---
    s5 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s5, prs,
        "Archive Diagnostics and Model-Family Stability",
        f"All 64 Model Variants Hold Rule B ({rob['margin_to_spread_ratio']:.2f}x Margin) and Beat Shortcuts {min(fal['ratio_S1'], fal['ratio_S2'], fal['ratio_S3']):.0f}x to {fal['ratio_reflex']:.0f}x",
        5,
    )
    img5 = _chart_slide5_variants(fig)
    s5.shapes.add_picture(io.BytesIO(img5), Inches(0.45), Inches(1.18), width=Inches(7.05))

    rows5 = [
        ["Golden Chain (MMPP + TWFE + MLE)", f"{fal['F1_gold']:.4f}", f"{fal['F2_gold_drop_aud']:,.1f}", f"{fal['F3_gold_ratio']:.4f}", f"{fal['composite_golden']:.2f}", "1.0x"],
        ["S1 Shortcut (Voronoi / CTMC)", f"{fal['F1_rival']:.4f}", f"{fal['F2_gold_drop_aud']:,.1f}", f"{fal['F3_gold_ratio']:.4f}", f"{fal['composite_S1']:.2f}", f"{fal['ratio_S1']:.1f}x"],
        ["S2 Shortcut (Audit OLS / Mean)", f"{fal['F1_gold']:.4f}", f"{fal['F2_rival_drop_aud']:,.1f}", f"{fal['F3_gold_ratio']:.4f}", f"{fal['composite_S2']:.2f}", f"{fal['ratio_S2']:.1f}x"],
        ["S3 Shortcut (Intake Reason Tags)", f"{fal['F1_gold']:.4f}", f"{fal['F2_gold_drop_aud']:,.1f}", f"{fal['F3_rival_ratio']:.4f}", f"{fal['composite_S3']:.2f}", f"{fal['ratio_S3']:.1f}x"],
        ["Combined Reflex Shortcuts", f"{fal['F1_rival']:.4f}", f"{fal['F2_rival_drop_aud']:,.1f}", f"{fal['F3_rival_ratio']:.4f}", f"{fal['composite_reflex']:.2f}", f"{fal['ratio_reflex']:.1f}x"],
    ]
    _add_table(
        s5, 7.62, 1.24, 5.20, 2.55,
        ["Specification", f"F1 ({fal['F1_obs']:.3f})", "F2 (-2,664)", f"F3 ({fal['F3_obs_ratio']:.3f})", "Err", "Ratio"],
        rows5, [1.80, 0.72, 0.80, 0.72, 0.56, 0.60],
        font_size=7.8, hi_row=0, right_cols={1, 2, 3, 4, 5},
    )
    _add_callout_box(
        s5, 7.62, 3.96, 5.20, 2.90,
        "Clearance Margin, Bootstrap Precision, and Perturbations",
        [
            f"64-variant Cartesian battery (4 MMPP x 4 TWFE x 4 additive-intensity variants): {rob['variants_matching_call']}/{rob['variants_total']} adopt Rule B with zero ceiling crossings on Keep Current, Rule A, or Rule B.",
            f"Clearance margin: Rule B clears AUD 50.00 M by AUD {rob['nearest_clearance_aud_m']:.2f} M against a maximum 64-variant spread of AUD {rob['max_variant_spread_3dp']:.3f} M ({rob['margin_to_spread_ratio']:.2f}x).",
            f"Cluster bootstrap precision (BOOTSTRAP_SEED = {rob['bootstrap_seed']}, B = {rob['bootstrap_reps']}): Rule B SE = AUD {rob['bootstrap_se_by_rule']['Rule B']:.3f} M ({rob['bootstrap_se_clearance_by_rule']['Rule B']:.1f} SE below ceiling); 6/6 +/-20% layer forcing perturbations hold Rule B (range AUD {rob['rule_b_pert_min']:.2f} M to AUD {rob['rule_b_pert_max']:.2f} M).",
        ],
        bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=8.4,
    )

    # --- SLIDE 6: Tempting Wrong Approaches Audit ---
    s6 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s6, prs,
        "Independence and Shortcut Failure Audit",
        "Each Single-Step Shortcut Flips the Call to a Different Wrong Option Across AUD 50.00 M",
        6,
    )
    audit_rows = [
        ["Golden (MMPP + TWFE + Additive MLE)", f"{tot['Keep Current']:.2f}", f"{tot['Rule A']:.2f}", f"{tot['Rule B']:.2f}", f"{tot['Rule C']:.2f}", "Rule B", f"Passes F1, F2, F3 (err {fal['composite_golden']:.2f})"],
        ["Drop Step 1 only (Voronoi Half-Intervals)", f"{rt['S1_dropped']['totals']['Keep Current']:.2f}", f"{rt['S1_dropped']['totals']['Rule A']:.2f}", f"{rt['S1_dropped']['totals']['Rule B']:.2f}", f"{rt['S1_dropped']['totals']['Rule C']:.2f}", rt["S1_dropped"]["call"], f"Refuted by F1 ({fal['F1_obs']:.4f} vs 0.0000)"],
        ["Drop Step 1 only (Non-Informative CTMC)", f"{rt['S1_ctmc_dropped']['totals']['Keep Current']:.2f}", f"{rt['S1_ctmc_dropped']['totals']['Rule A']:.2f}", f"{rt['S1_ctmc_dropped']['totals']['Rule B']:.2f}", f"{rt['S1_ctmc_dropped']['totals']['Rule C']:.2f}", rt["S1_ctmc_dropped"]["call"], f"Refuted by F1 ({fal['F1_obs']:.4f} vs 0.0000)"],
        ["Drop Step 2 only (Audit-Trained OLS)", f"{rt['S2_dropped']['totals']['Keep Current']:.2f}", f"{rt['S2_dropped']['totals']['Rule A']:.2f}", f"{rt['S2_dropped']['totals']['Rule B']:.2f}", f"{rt['S2_dropped']['totals']['Rule C']:.2f}", rt["S2_dropped"]["call"], f"Refuted by F2 ({fal['F2_obs_drop_aud']:,.1f} vs 0.0)"],
        ["Drop Step 3 only (Claimant Intake Tags)", f"{rt['S3_dropped']['totals']['Keep Current']:.2f}", f"{rt['S3_dropped']['totals']['Rule A']:.2f}", f"{rt['S3_dropped']['totals']['Rule B']:.2f}", f"{rt['S3_dropped']['totals']['Rule C']:.2f}", rt["S3_dropped"]["call"], f"Refuted by F3 ({fal['F3_obs_ratio']:.4f} vs 0.0000)"],
        ["Combined Reflex (Voronoi + OLS + Intake)", f"{rt['reflex']['totals']['Keep Current']:.2f}", f"{rt['reflex']['totals']['Rule A']:.2f}", f"{rt['reflex']['totals']['Rule B']:.2f}", f"{rt['reflex']['totals']['Rule C']:.2f}", rt["reflex"]["call"], f"Fails F1, F2, F3 (err {fal['composite_reflex']:.2f})"],
        ["Direct Face-Value (Raw Share + Mean + Tag)", f"{rt['direct']['totals']['Keep Current']:.2f}", f"{rt['direct']['totals']['Rule A']:.2f}", f"{rt['direct']['totals']['Rule B']:.2f}", f"{rt['direct']['totals']['Rule C']:.2f}", rt["direct"]["call"], "Fails F1, F2, F3 across all layers"],
        ["Strict Cutoff Route (rev>=4, tau<=4, x>0)", f"{rt['cutoff']['totals']['Keep Current']:.2f}", f"{rt['cutoff']['totals']['Rule A']:.2f}", f"{rt['cutoff']['totals']['Rule B']:.2f}", f"{rt['cutoff']['totals']['Rule C']:.2f}", rt["cutoff"]["call"], "Truncates sleepers, resets, and passkeys"],
    ]
    _add_table(
        s6, 0.5, 1.24, 12.33, 3.85,
        ["Analytical Route", "Keep Cur.", "Rule A", "Rule B", "Rule C", "Implied Call", "Refuting Archive Check"],
        audit_rows, [3.35, 0.95, 0.90, 0.90, 0.90, 1.35, 3.98],
        font_size=8.6, hi_row=0, right_cols={1, 2, 3, 4},
    )
    _add_callout_box(
        s6, 0.5, 5.30, 12.33, 1.54,
        "Why Fixing Only One Analytical Layer Still Produces the Wrong Decision",
        [
            f"Three distinct single-drop wrong options: omitting Step 1 picks {rt['S1_dropped']['call']} (AUD {rt['S1_dropped']['totals']['Rule A']:.2f} M); omitting Step 2 picks {rt['S2_dropped']['call']} (Rule B pushed to AUD {rt['S2_dropped']['totals']['Rule B']:.2f} M); omitting Step 3 picks {rt['S3_dropped']['call']} (AUD {rt['S3_dropped']['totals']['Keep Current']:.2f} M).",
            f"Fixing any single layer alone from the reflex baseline leaves the call wrong: fixing S1 alone picks {rt['S1_fixed_alone']['call']} (AUD {rt['S1_fixed_alone']['totals']['Keep Current']:.2f} M), fixing S2 alone picks {rt['S2_fixed_alone']['call']} (AUD {rt['S2_fixed_alone']['totals']['Keep Current']:.2f} M), and fixing S3 alone picks {rt['S3_fixed_alone']['call']} (Rule B at AUD {rt['S3_fixed_alone']['totals']['Rule B']:.2f} M).",
        ],
        bg_color=BG_CORAL, border_color=CORAL, title_color=CORAL, font_size=8.8,
    )

    # --- SLIDE 7: FY2027/28 Operational Deployment Controls ---
    s7 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s7, prs,
        "Implementation Governance | 1 July 2027 Cutover",
        "Rule B Cutover Controls: 33,500 Annual Alerts With Quarterly F1 to F3 Diagnostic Triggers",
        7,
    )
    s1r = fig["step1_detail"]["rails"]
    s2r = fig["step2_detail"]["rails"]
    s3r = fig["step3_detail"]["rails"]
    _add_callout_box(
        s7, 0.5, 1.24, 3.92, 4.15,
        "1. Persistent-Wallet Velocity Caps",
        [
            f"Outbound Remittance: enforce 74% velocity cap mitigation on 3,400 FY28 wallets (true MMPP occupancy {s1r['outbound_remit']['pi1_mmpp_pct']:.2f}%).",
            f"Gig Payout: enforce 70% velocity cap mitigation on 3,200 FY28 wallets (true MMPP occupancy {s1r['gig_payout']['pi1_mmpp_pct']:.2f}%).",
            f"PayID P2P (22% cap) and QR Merchant (18% cap): preserve lower friction where true occupancy sits near {s1r['payid_p2p']['pi1_mmpp_pct']:.1f}%.",
            "Quarterly pKYC audit: track 90-day next-review arrival contrast (F1) across rails to detect sleeper surveillance drift.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.7,
    )
    _add_callout_box(
        s7, 4.70, 1.24, 3.92, 4.15,
        "2. Commercial-Endpoint API Screening",
        [
            f"Outbound Remittance (82% screening, 145 endpoints) and Gig Payout (80% screening, 135 endpoints): maintain high API screening coverage where inter-audit drift plateaus rapidly.",
            f"PayID P2P (16% screening, 115 endpoints, continuous rate AUD {s2r['payid_p2p']['s_wk_aud']:,.0f}/wk) and QR Merchant (14% screening, 128 endpoints, AUD {s2r['qr_merchant']['s_wk_aud']:,.0f}/wk): retain periodic audit remediation resets without over-throttling.",
            f"Quarterly compliance check: verify within-endpoint post-audit drop (F2, currently {fal['F2_obs_drop_aud']:,.1f} AUD/wk) alongside flat billing disputes.",
        ],
        bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=8.6,
    )
    _add_callout_box(
        s7, 8.90, 1.24, 3.93, 4.15,
        "3. Disputed-Transfer ATO & APP Controls",
        [
            f"Retail PayID P2P and QR Merchant: activate 86% APP scam controls where deconvolved APP scams reach AUD {s3r['payid_p2p']['est_scam_fy28_aud_m']:.2f} M and AUD {s3r['qr_merchant']['est_scam_fy28_aud_m']:.2f} M.",
            f"Cross-border Outbound Remittance and Gig Payout: deploy 88% ATO controls where deconvolved ATO exposure reaches AUD {s3r['outbound_remit']['est_ato_fy28_aud_m']:.2f} M and AUD {s3r['gig_payout']['est_ato_fy28_aud_m']:.2f} M.",
            f"Quarterly dispute QA: track zero-SMS passkey reported-ATO persistence (F3, currently {fal['F3_obs_ratio']:.4f}) to monitor scam misreporting.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.6,
    )
    _add_callout_box(
        s7, 0.5, 5.58, 12.33, 1.26,
        f"Governance Sign-Off and Alert Capacity ({WD.PERSONAS['ops'][0]}, {WD.PERSONAS['cro'][0]}, {WD.PERSONAS['chair'][0]})",
        [
            f"Investigator workload: Rule B requires 33,500 estimated annual alerts (12,700 fewer than Rule C's 46,200 alerts, a 27.5% alert-load reduction) while keeping AUD {hr['Rule B']:.2f} M safeguarding headroom below AUD 50.00 M.",
            "Escalation trigger: if quarterly re-estimation lifts projected FY2027/28 unmitigated outflows above AUD 48.00 M, convene an out-of-cycle Risk Committee review to stage Rule C controls.",
        ],
        bg_color=BG_TEAL, border_color=TEAL, title_color=NAVY, font_size=8.8,
    )

    out_path = os.path.join(golden_dir, WD.GOLDEN_FILES["pptx"])
    prs.save(out_path)
    c_dt, m_dt = WD.GOLDEN_STAMPS[WD.GOLDEN_FILES["pptx"]]
    postprocess.normalize_pptx(
        out_path,
        creator=WD.PERSONAS["analytics"][0],
        last_by=WD.PERSONAS["chair"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="CoralPay FY2027/28 NPP Real-Time AML Monitoring Rule Selection",
        company=WD.ORG,
        revision=5,
        total_time=118,
    )
    return out_path


def build_deliverables():
    with open(os.path.join(HERE, "figures.json"), "r", encoding="utf-8") as fh:
        fig = json.load(fh)
    _d1, _d1u, _d2, d3, _ctrl, _p = RES.load_pack(WD.TARGET_DIR)

    if os.path.isdir(WD.GOLDEN_DIR):
        shutil.rmtree(WD.GOLDEN_DIR)
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)

    csv_p = _write_golden_csv(WD.GOLDEN_DIR, fig)
    pptx_p = _write_golden_pptx(WD.GOLDEN_DIR, fig, d3)

    fallback = {fname: m_dt for fname, (_, m_dt) in WD.GOLDEN_STAMPS.items()}
    postprocess.own_mtimes(WD.GOLDEN_DIR, fallback)

    files = sorted(os.listdir(WD.GOLDEN_DIR))
    expected = sorted(WD.GOLDEN_FILES.values())
    assert files == expected, f"Golden dir mismatch: {files} vs {expected}"
    print(f"Built golden deliverables: {csv_p} and {pptx_p}")
    return csv_p, pptx_p


if __name__ == "__main__":
    build_deliverables()
