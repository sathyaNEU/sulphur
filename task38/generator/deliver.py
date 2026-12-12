#!/usr/bin/env python3
"""task38/generator/deliver.py: Build the two requested golden deliverables under task38/golden/
strictly from generator/figures.json (and target/ telemetry for the Slide 4 empirical lead profile),
polished for golden-realism and normalized via postprocess.normalize_pptx and postprocess.own_mtimes:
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
    # Strip any remaining tEXt/iTXt/zTXt chunks defensively so audit_containers is 100% clean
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
        "l2_detector_leakage_aud_m",
        "l3_cascade_outflows_aud_m",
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
                "l2_detector_leakage_aud_m": f"{row['l2_detector_leakage_aud_m']:.2f}",
                "l3_cascade_outflows_aud_m": f"{row['l3_cascade_outflows_aud_m']:.2f}",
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
    ax.bar(x, l2, w, bottom=l1, label="Layer 2: Scam/ATO Detector Leakage", color=HEX_TEAL)
    ax.bar(x, l3, w, bottom=l1 + l2, label="Layer 3: Multi-Hop Cascade Outflows", color=HEX_GOLD)

    # Highlight Rule B border
    ax.bar(
        [2], [tots[2]], w + 0.04, fill=False, edgecolor=HEX_TEAL, linewidth=2.4, zorder=5
    )

    ax.axhline(50.0, color=HEX_CORAL, linestyle="--", linewidth=2.0, zorder=6)
    ax.text(3.48, 51.6, "Ceiling: AUD 50.00 M", color=HEX_CORAL, fontsize=9.0, fontweight="bold", ha="right")

    for i, tot in enumerate(tots):
        tag = "ADOPT" if rules[i] == "Rule B" else ("BREACH" if tot >= 50.0 else "HIGHER FRICTION")
        col = HEX_TEAL if rules[i] == "Rule B" else (HEX_CORAL if tot >= 50.0 else HEX_SLATE)
        if rules[i] == "Rule B":
            ax.text(i, tot + 0.9, f"AUD {tot:.2f} M (ADOPT)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=col,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2, "alpha": 0.92}, zorder=7)
        else:
            ax.text(i, tot + 1.4, f"AUD {tot:.2f} M\n({tag})", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color=col)

    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"{r}\n({WD.RULE_META[r]['est_annual_alerts']:,} alerts)" for r in rules], fontsize=8.8
    )
    ax.set_ylabel("Projected FY2027/28 Unmitigated Outflows (AUD M)", fontsize=9.5, color=HEX_NAVY)
    ax.set_ylim(0, 74)
    ax.set_title("Projected FY2027/28 Illicit Outflows by Candidate Monitoring Rule", fontsize=10.8, fontweight="bold", color=HEX_NAVY, pad=10)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=8.0)
    ax.grid(axis="y", linestyle=":", alpha=0.45, color=HEX_SLATE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    f.tight_layout()
    return _fig_to_clean_png(f)


def _chart_slide2_step1(fig):
    """Dual-panel Step 1 chart: rail mule occupancy (Raw/LOCF vs MMPP) and Rule L1 comparison."""
    f, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.9, 4.95), gridspec_kw={"height_ratios": [1.05, 1.0]})
    rails = WD.RAILS
    r_lbls = [WD.RAIL_LABELS[r] for r in rails]
    x = np.arange(len(rails))
    raw_p = [fig["step1_detail"]["rails"][r]["pi1_raw_pct"] for r in rails]
    locf_p = [fig["step1_detail"]["rails"][r]["pi1_locf_pct"] for r in rails]
    mmpp_p = [fig["step1_detail"]["rails"][r]["pi1_mmpp_pct"] for r in rails]

    bw = 0.25
    ax1.bar(x - bw, raw_p, bw, label="Raw Review Share", color=HEX_LIGHT, edgecolor=HEX_SLATE, linewidth=0.6)
    ax1.bar(x, locf_p, bw, label="Forward-Fill LOCF", color=HEX_CORAL, alpha=0.85)
    ax1.bar(x + bw, mmpp_p, bw, label="2-State MMPP MLE (Golden)", color=HEX_NAVY)
    for i in range(len(rails)):
        ax1.text(x[i] + bw, mmpp_p[i] + 0.8, f"{mmpp_p[i]:.1f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=HEX_NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(r_lbls, fontsize=8.5)
    ax1.set_ylabel("Active Mule Share (%)", fontsize=8.8, color=HEX_NAVY)
    ax1.set_ylim(0, 38)
    ax1.set_title("State-Dependent Review Rates Overstate Retail Rails and Understate Sleeper Rails", fontsize=9.8, fontweight="bold", color=HEX_NAVY)
    ax1.legend(loc="upper center", ncol=3, frameon=False, fontsize=7.8)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    rules = WD.RULES
    xr = np.arange(len(rules))
    g1 = [fig["step1_golden"][r] for r in rules]
    ff1 = [fig["step1_detail"]["shortcuts"]["forward_fill_locf"][r] for r in rules]
    ct1 = [fig["step1_detail"]["shortcuts"]["ctmc_noninformative"][r] for r in rules]
    ax2.bar(xr - bw, g1, bw, label="MMPP Golden", color=HEX_NAVY)
    ax2.bar(xr, ff1, bw, label="Forward-Fill LOCF", color=HEX_CORAL, alpha=0.85)
    ax2.bar(xr + bw, ct1, bw, label="Non-Informative CTMC", color=HEX_GOLD, alpha=0.85)
    for i in range(len(rules)):
        ax2.text(xr[i] - bw, g1[i] + 0.5, f"{g1[i]:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=HEX_NAVY)
    ax2.set_xticks(xr)
    ax2.set_xticklabels(rules, fontsize=8.5)
    ax2.set_ylabel("FY2027/28 L1 Outflow (AUD M)", fontsize=8.8, color=HEX_NAVY)
    ax2.set_ylim(0, 29)
    ax2.set_title("Rule A L1 Jumps From AUD 11.82 M (LOCF) to AUD 23.29 M (MMPP)", fontsize=9.8, fontweight="bold", color=HEX_NAVY)
    ax2.legend(loc="upper right", ncol=3, frameon=False, fontsize=7.6)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    f.tight_layout(h_pad=1.4)
    return _fig_to_clean_png(f)


def _chart_slide3_step2(fig, d2):
    """Step 2 chart: 72 historical retraining cycles vs N_eff = sum(N*(1-2e)^2) with rule placements."""
    f, ax = plt.subplots(figsize=(6.9, 4.95))
    s_hat = {fd: fig["step2_detail"]["feeds"][fd]["s_hat"] for fd in WD.FEEDS}
    c_mm = fig["step2_detail"]["curve_mm"]
    lf, A, K = c_mm["L_floor"], c_mm["A_drop"], c_mm["K_half"]

    x_mix, y_mix, x_sf, y_sf = [], [], [], []
    for cyc in d2["cycles"]:
        neff = sum(cyc["counts"][fd] * (s_hat[fd] ** 2) for fd in WD.HIST_FEEDS)
        if cyc["single_feed"] is None:
            x_mix.append(neff / 1000.0)
            y_mix.append(cyc["miss_obs"] * 100.0)
        else:
            x_sf.append(neff / 1000.0)
            y_sf.append(cyc["miss_obs"] * 100.0)

    ax.scatter(x_mix, y_mix, s=26, color=HEX_SLATE, alpha=0.65, label="Mixed Production Cycles (n=48)", zorder=3)
    ax.scatter(x_sf, y_sf, s=36, color=HEX_GOLD, marker="D", edgecolor=HEX_NAVY, linewidth=0.5, label="Single-Feed Shadow Cycles (n=24)", zorder=4)

    xs = np.linspace(2.5, 80.0, 250)
    ys = (lf + A / (1.0 + (xs * 1000.0) / K)) * 100.0
    ax.plot(xs, ys, color=HEX_NAVY, linewidth=2.2, label="Fitted Michaelis-Menten on N*(1-2e)^2", zorder=5)

    # Explicit non-overlapping callout positions in clean whitespace
    callout_xy = {
        "Keep Current": (26.0, 45.5),
        "Rule A": (2.5, 25.5),
        "Rule B": (35.5, 39.2),
        "Rule C": (52.0, 31.0),
    }
    for rule in WD.RULES:
        rp = fig["step2_detail"]["rule_pools"][rule]
        xr = rp["n_eff_s2"] / 1000.0
        yr = rp["miss_rate_golden_pct"]
        col = HEX_TEAL if rule == "Rule B" else (HEX_CORAL if rule == "Rule A" else HEX_NAVY)
        ax.scatter([xr], [yr], s=85, color=col, edgecolor="white", linewidth=1.3, zorder=7)
        tx, ty = callout_xy[rule]
        ax.annotate(
            f"{rule}: AUD {fig['step2_golden'][rule]:.2f} M\n(N_eff={xr:.1f}k, raw={rp['n_raw']//1000}k)",
            xy=(xr, yr),
            xytext=(tx, ty),
            fontsize=7.8,
            fontweight="bold",
            color=col,
            bbox={"facecolor": "white", "edgecolor": col, "boxstyle": "round,pad=0.25", "lw": 0.7, "alpha": 0.95},
            arrowprops={"arrowstyle": "->", "color": col, "lw": 1.1},
            zorder=8,
        )

    ax.set_xlabel("Effective Training Information N_eff = sum(N_f * (1 - 2e_f)^2) (thousands)", fontsize=9.0, color=HEX_NAVY)
    ax.set_ylabel("Realized / Projected Detector Miss Rate (%)", fontsize=9.0, color=HEX_NAVY)
    ax.set_xlim(0, 82)
    ax.set_ylim(14, 62)
    ax.set_title("All 72 Retraining Cycles Collapse onto Signal-Squared Scaling (F2 RMSE 0.0120)", fontsize=9.9, fontweight="bold", color=HEX_NAVY)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=7.8)
    ax.grid(linestyle=":", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    f.tight_layout()
    return _fig_to_clean_png(f)


def _chart_slide4_step3(fig, d3):
    """Dual-panel Step 3 chart: empirical pre-alert lead profile around qr_merchant z>=4.0 + rail exposure."""
    f, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.9, 4.95), gridspec_kw={"height_ratios": [1.12, 1.0]})

    bg = d3["bg"]
    mu_how = {r: np.mean(bg[r], axis=1) for r in WD.RAILS}
    sd_how = {r: np.std(bg[r], axis=1, ddof=1) for r in WD.RAILS}
    lags = np.arange(-10, 11)
    prof_up = [[] for _ in lags]
    prof_qr = [[] for _ in lags]
    prof_p2p = [[] for _ in lags]
    for c in d3["cascades"]:
        how = c["how"]
        z = np.array([(c["mat"][ri] - mu_how[r][how]) / sd_how[r][how] for ri, r in enumerate(WD.RAILS)])
        hits = np.where(z[1] >= 4.0)[0]
        if len(hits) == 0:
            continue
        tq = int(hits[0])
        if tq < 10 or tq + 11 > WD.WIN_MINUTES:
            continue
        for k, dmin in enumerate(lags):
            idx = tq + dmin
            prof_qr[k].append(float(z[1, idx]))
            prof_p2p[k].append(float(z[0, idx]))
            prof_up[k].append(float(max(z[2, idx], z[3, idx])))

    m_qr = [np.mean(v) for v in prof_qr]
    m_p2p = [np.mean(v) for v in prof_p2p]
    m_up = [np.mean(v) for v in prof_up]

    ax1.axvspan(-4, -1, color=HEX_TEAL, alpha=0.14, label="F3 Pre-Alert Window [t_q-4, t_q-1]")
    ax1.axvline(0, color=HEX_CORAL, linestyle="--", linewidth=1.2)
    ax1.plot(lags, m_up, color=HEX_TEAL, linewidth=2.3, marker="o", markersize=3.5, label="max(Outbound Remit, Gig Payout) z")
    ax1.plot(lags, m_qr, color=HEX_CORAL, linewidth=2.1, marker="s", markersize=3.2, label="QR Merchant (Cash-Out Sink) z")
    ax1.plot(lags, m_p2p, color=HEX_GOLD, linewidth=1.6, linestyle="-.", label="PayID P2P z")
    ax1.text(-2.5, 4.4, f"Lead Contrast F3:\n+{fig['falsification']['F3_obs_lead_sd']:.2f} SD",
             fontsize=7.8, fontweight="bold", color=HEX_TEAL, ha="center",
             bbox={"facecolor": "white", "edgecolor": HEX_TEAL, "boxstyle": "round,pad=0.22", "lw": 0.7, "alpha": 0.92})
    ax1.set_ylim(-0.6, 10.2)
    ax1.set_xlabel("Minutes Relative to QR Merchant Crossing z >= 4.0 (t_q = 0)", fontsize=8.4, color=HEX_NAVY)
    ax1.set_ylabel("Mean Hour-of-Week z", fontsize=8.4, color=HEX_NAVY)
    ax1.set_title("Upstream Entry Rails Surge 4 to 8 Minutes Before Downstream QR Merchant Peaks", fontsize=9.5, fontweight="bold", color=HEX_NAVY)
    ax1.legend(loc="upper center", ncol=2, frameon=True, facecolor="white", edgecolor=HEX_LIGHT, fontsize=7.0)
    ax1.grid(linestyle=":", alpha=0.45)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    rails = WD.RAILS
    x = np.arange(len(rails))
    bw = 0.27
    g_exp = [fig["step3_detail"]["rail_exposure_golden"][r] for r in rails]
    pk_exp = [fig["step3_detail"]["rail_exposure_peak_z"][r] for r in rails]
    pr_exp = [fig["step3_detail"]["rail_exposure_direct"][r] for r in rails]
    ax2.bar(x - bw, g_exp, bw, label="CUSUM Earliest Onset (Golden)", color=HEX_NAVY)
    ax2.bar(x, pk_exp, bw, label="Peak Hour-of-Week z-Score", color=HEX_CORAL, alpha=0.85)
    ax2.bar(x + bw, pr_exp, bw, label="Primary Gross Alert Rail", color=HEX_LIGHT, edgecolor=HEX_SLATE, linewidth=0.6)
    for i in range(len(rails)):
        ax2.text(x[i] - bw, g_exp[i] + 0.5, f"{g_exp[i]:.2f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=HEX_NAVY)
    ax2.set_xticks(x)
    ax2.set_xticklabels([WD.RAIL_LABELS[r] for r in rails], fontsize=8.5)
    ax2.set_ylabel("FY2027/28 Exposure (AUD M)", fontsize=8.6, color=HEX_NAVY)
    ax2.set_ylim(0, 26)
    ax2.set_title("Attributed FY2027/28 Cascade Exposure by Originating Rail (AUD M)", fontsize=9.6, fontweight="bold", color=HEX_NAVY)
    ax2.legend(loc="upper right", ncol=3, frameon=False, fontsize=7.3)
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    f.tight_layout(h_pad=1.35)
    return _fig_to_clean_png(f)


def _chart_slide5_variants(fig):
    """64-variant Cartesian total-outflow ranges + 6 forcing perturbations vs AUD 50.00 M ceiling."""
    f, ax = plt.subplots(figsize=(6.9, 4.8))
    rules = WD.RULES
    y = np.arange(len(rules))

    v1s = list(fig["step1_detail"]["variants"].values())
    v2s = list(fig["step2_detail"]["variants"].values())
    v3s = list(fig["step3_detail"]["variants"].values())
    lo, hi, g = [], [], []
    for r in rules:
        vals = [a[r] + b[r] + c[r] for a in v1s for b in v2s for c in v3s]
        lo.append(min(vals))
        hi.append(max(vals))
        g.append(fig["combine_totals"][r])

    ax.axvline(50.0, color=HEX_CORAL, linestyle="--", linewidth=2.2, zorder=5)
    ax.text(51.0, 1.50, "Safeguarding Ceiling\nAUD 50.00 M", color=HEX_CORAL, fontsize=8.8, fontweight="bold", va="center", ha="left",
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.2, "alpha": 0.9})

    for i, r in enumerate(rules):
        col = HEX_TEAL if r == "Rule B" else (HEX_CORAL if g[i] >= 50.0 else HEX_SLATE)
        ax.hlines(i, lo[i], hi[i], color=col, linewidth=7.5, alpha=0.35, zorder=3)
        ax.scatter([g[i]], [i], s=110, color=col, edgecolor="white", linewidth=1.3, zorder=6)
        if r == "Rule B":
            ax.text(lo[i] - 1.1, i, f"{g[i]:.2f} M  [{lo[i]:.2f} to {hi[i]:.2f}]", va="center", ha="right", fontsize=8.6, fontweight="bold", color=col)
        else:
            ax.text(hi[i] + 1.0, i, f"{g[i]:.2f} M  [{lo[i]:.2f} to {hi[i]:.2f}]", va="center", ha="left", fontsize=8.6, fontweight="bold", color=col)

    rb_perts = [p["rule_b_total"] for p in fig["robustness"]["perturbations"]]
    ax.scatter(rb_perts, [2.30] * len(rb_perts), s=38, marker="D", color=HEX_GOLD, edgecolor=HEX_NAVY, linewidth=0.5, label="Rule B +/-20% Layer Perturbations (6/6 < 50 M)", zorder=7)

    ax.set_yticks(y)
    ax.set_yticklabels(rules, fontsize=9.4, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(20, 76)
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
    """Add consistent header chrome, title placeholder, and source/page footer."""
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.07))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    # Eyebrow label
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

    # Slide title placed directly in the slide's title placeholder so docProps/app.xml carries real titles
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
    r.font.size = Pt(16.8)
    r.font.bold = True
    r.font.color.rgb = NAVY

    # Divider line
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.06), Inches(12.33), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = LINE_GREY
    div.line.fill.background()

    # Footer strip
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


def _add_callout_box(slide, left, top, width, height, title, bullets, bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=9.2):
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
    tf.margin_top = Inches(0.11)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    p0.space_after = Pt(5)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(font_size + 1.1)
    r0.font.bold = True
    r0.font.color.rgb = title_color

    for b in bullets:
        pb = tf.add_paragraph()
        pb.alignment = PP_ALIGN.LEFT
        pb.space_after = Pt(4.5)
        rb = pb.add_run()
        rb.text = b
        rb.font.name = "Calibri"
        rb.font.size = Pt(font_size)
        rb.font.color.rgb = INK


def _write_golden_pptx(golden_dir, fig, d2, d3):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[5]

    # --- SLIDE 1: Committed Recommendation and Option Comparison ---
    s1 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s1, prs,
        "Board Risk Committee Decision | CP-RC-FY28-04",
        "Adopt Rule B (AUD 45.31 M vs AUD 50.00 M Ceiling) as CoralPay's Least-Disruptive FY2027/28 NPP Monitoring Rule",
        1,
    )
    # Committed call banner
    _add_callout_box(
        s1, 0.5, 1.18, 12.33, 0.80,
        "Board Risk Committee Call: Adopt Rule B (33,500 est. annual alerts); reject Keep Current and Rule A; avoid Rule C and emergency throttle",
        [
            "Rule B projects AUD 45.31 M in FY2027/28 unmitigated illicit outflows (AUD 4.69 M below the AUD 50.00 M safeguarding ceiling). Keep Current (AUD 58.18 M) and Rule A (AUD 59.90 M) breach the ceiling, while Rule C (AUD 27.04 M) adds 12,700 unnecessary annual alerts.",
        ],
        bg_color=BG_TEAL, border_color=TEAL, title_color=NAVY, font_size=9.2,
    )
    img1 = _chart_slide1_overview(fig)
    s1.shapes.add_picture(io.BytesIO(img1), Inches(0.45), Inches(2.08), width=Inches(7.05))

    rows1 = [
        [
            r["rule_name"],
            f"{r['est_annual_alerts']:,}",
            f"{r['l1_persistent_mule_aud_m']:.2f}",
            f"{r['l2_detector_leakage_aud_m']:.2f}",
            f"{r['l3_cascade_outflows_aud_m']:.2f}",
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
            "1. Persistent mule wallets (L1, AUD 16.40 M): 2-state MMPP corrects state-dependent pKYC review rates, raising Rule A to AUD 23.29 M.",
            "2. Scam/ATO detector (L2, AUD 20.82 M): Dual-reviewer concordance and (1-2e)^2 scaling show Forensic Desk beats Rule A's noisy crowd feed (AUD 23.22 M).",
            "3. Multi-hop cascades (L3, AUD 8.10 M): Earliest hour-of-week onset moves 81.7% of origins to Outbound Remittance and Gig Payout, exposing Keep Current (AUD 20.46 M).",
        ],
        bg_color=BG_LIGHT, border_color=LINE_GREY, title_color=NAVY, font_size=8.7,
    )

    # --- SLIDE 2: Independent Step 1 (MMPP Persistent Mule Wallets) ---
    s2 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s2, prs,
        "Independent Step 1 | Persistent Mule-Wallet Illicit Outflows",
        "State-Dependent pKYC Review Rates Reverse Rail Exposure, Lifting Rule A L1 to AUD 23.29 M",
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
    b1 = fig["bands"]["step1"]
    _add_callout_box(
        s2, 7.62, 3.45, 5.20, 3.42,
        "Step 1 Estimation and Archive Verification (F1)",
        [
            f"Archive scope: {fig['controls']['registry_active_wallets']:,} active FY25-FY27 wallets ({fig['controls']['registry_closed_pre_fy25']:,} pre-FY25 closed excluded) and {fig['controls']['reviews_unique_rows']:,} unique pKYC reviews ({fig['controls']['reviews_duplicates_removed']:,} duplicate batch rows removed).",
            f"Arrival-rate reversal (F1): Truncation-free 90-day next-review contrast (QR Merchant minus Outbound Remittance) is {fig['falsification']['F1_obs']:.4f} observed vs {fig['falsification']['F1_gold']:.4f} MMPP and 0.0000 under LOCF/CTMC.",
            f"Step 1 FY2027/28 L1 outflows (AUD M): Keep Current {fig['step1_golden']['Keep Current']:.2f} ({b1['Keep Current'][0]:.2f} to {b1['Keep Current'][1]:.2f}), Rule A {fig['step1_golden']['Rule A']:.2f} ({b1['Rule A'][0]:.2f} to {b1['Rule A'][1]:.2f}), Rule B {fig['step1_golden']['Rule B']:.2f} ({b1['Rule B'][0]:.2f} to {b1['Rule B'][1]:.2f}), Rule C {fig['step1_golden']['Rule C']:.2f} ({b1['Rule C'][0]:.2f} to {b1['Rule C'][1]:.2f}).",
            "Shortcut impact: Forward-fill LOCF drops Rule A to AUD 11.82 M and inflates Rule B to AUD 21.74 M, falsely qualifying Rule A.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.6,
    )

    # --- SLIDE 3: Independent Step 2 (Noisy Label Information) ---
    s3 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s3, prs,
        "Independent Step 2 | Real-Time Scam and Account-Takeover Detector Leakage",
        "Signal-Squared Scaling Places Rule B at AUD 20.82 M While Exposing Rule A's Crowd Feed at AUD 23.22 M",
        3,
    )
    img3 = _chart_slide3_step2(fig, d2)
    s3.shapes.add_picture(io.BytesIO(img3), Inches(0.45), Inches(1.18), width=Inches(7.05))

    rows3 = []
    short_f = {
        "feed_forensic_desk": "Forensic Desk (New)",
        "feed_partner_bank": "Partner Bank",
        "feed_legacy_ops": "Legacy Ops",
        "feed_branch_escalations": "Branch Escalations",
        "feed_crowd_report": "Crowd Report (New)",
    }
    for fd in ["feed_forensic_desk", "feed_partner_bank", "feed_legacy_ops", "feed_branch_escalations", "feed_crowd_report"]:
        ff = fig["step2_detail"]["feeds"][fd]
        rows3.append([
            short_f[fd],
            f"{ff['p_disagree']*100:.1f}%",
            f"{ff['e_hat_pct']:.2f}%",
            f"{ff['s_sq']:.4f}",
        ])
    _add_table(
        s3, 7.62, 1.24, 5.20, 2.35,
        ["Labelling Feed", "Disagree", "Flip e_hat", "(1-2e)^2"],
        rows3, [2.15, 0.90, 1.05, 1.10],
        font_size=8.4, hi_row=0, right_cols={1, 2, 3},
    )
    b2 = fig["bands"]["step2"]
    _add_callout_box(
        s3, 7.62, 3.74, 5.20, 3.12,
        "Step 2 Concordance Inversion and Archive Verification (F2)",
        [
            f"Unlabelled concordance: {fig['controls']['concordance_unique_rows']:,} unique dual-reviewer pairs ({fig['controls']['concordance_duplicates_removed']:,} duplicates removed) recover e_hat via p_disagree = 2e(1-e) across all five feeds.",
            f"Empirical exponent check (F2): Joint within+cross MLE estimates beta_hat = {fig['step2_detail']['free_exponent_beta_hat']:.4f} (theoretical 2.0000); single-feed historical RMSE is {fig['falsification']['F2_gold_sf_rmse']:.4f} vs {fig['falsification']['F2_rival_acc_rmse']:.4f} under N*(1-e) and {fig['falsification']['F2_rival_lin_rmse']:.4f} under N*(1-2e).",
            f"Step 2 FY2027/28 L2 leakage on AUD 60.0 M baseline: Keep Current {fig['step2_golden']['Keep Current']:.2f} ({b2['Keep Current'][0]:.2f} to {b2['Keep Current'][1]:.2f}), Rule A {fig['step2_golden']['Rule A']:.2f} ({b2['Rule A'][0]:.2f} to {b2['Rule A'][1]:.2f}), Rule B {fig['step2_golden']['Rule B']:.2f} ({b2['Rule B'][0]:.2f} to {b2['Rule B'][1]:.2f}), Rule C {fig['step2_golden']['Rule C']:.2f} ({b2['Rule C'][0]:.2f} to {b2['Rule C'][1]:.2f}).",
        ],
        bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=8.5,
    )

    # --- SLIDE 4: Independent Step 3 (Multi-Hop Cascade Origin Attribution) ---
    s4 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s4, prs,
        "Independent Step 3 | Multi-Hop Instant-Rail Cascade Outflows",
        "Hour-of-Week Earliest Onset Assigns 81.7% of Cascades Upstream, Cutting Rule B L3 to AUD 8.10 M",
        4,
    )
    img4 = _chart_slide4_step3(fig, d3)
    s4.shapes.add_picture(io.BytesIO(img4), Inches(0.45), Inches(1.18), width=Inches(7.05))

    b3 = fig["bands"]["step3"]
    rows4 = [
        [
            r,
            ", ".join(WD.RAIL_LABELS[x] for x in sorted(WD.S3_RULE_BREAKERS[r])),
            f"{fig['step3_golden'][r]:.2f}",
            f"{fig['step3_detail']['shortcuts']['peak_how_z'][r]:.2f}",
        ]
        for r in WD.RULES
    ]
    _add_table(
        s4, 7.62, 1.24, 5.20, 2.22,
        ["Option", "Circuit Breakers", "CUSUM L3", "Peak-z L3"],
        rows4, [0.95, 2.35, 0.95, 0.95],
        font_size=8.1, hi_row=2, right_cols={2, 3},
    )
    _add_callout_box(
        s4, 7.62, 3.60, 5.20, 3.26,
        "Step 3 Onset Attribution and Pre-Alert Lead Test (F3)",
        [
            f"Telemetry scope: {fig['controls']['cascades_unique_rows']} unique cascades and {fig['controls']['telemetry_unique_rows']:,} minute telemetry rows (20,160 clean 168-hour AEST baseline rows + 57,600 incident-window rows).",
            f"Pre-alert lead contrast (F3): Upstream Outbound Remittance and Gig Payout average +{fig['falsification']['F3_obs_lead_sd']:.3f} SD above QR Merchant in [t_q-4, t_q-1] before QR Merchant crosses z >= 4.0 (golden model +{fig['falsification']['F3_gold_lead_sd']:.3f} SD vs 0.000 SD peak-z).",
            f"Originating-rail FY2027/28 exposure: Outbound Remittance AUD {fig['step3_rail_exposure']['outbound_remit']:.2f} M, Gig Payout AUD {fig['step3_rail_exposure']['gig_payout']:.2f} M, QR Merchant AUD {fig['step3_rail_exposure']['qr_merchant']:.2f} M, PayID P2P AUD {fig['step3_rail_exposure']['payid_p2p']:.2f} M.",
            f"Step 3 L3 bands (AUD M): Keep Current {fig['step3_golden']['Keep Current']:.2f} ({b3['Keep Current'][0]:.2f} to {b3['Keep Current'][1]:.2f}), Rule A {fig['step3_golden']['Rule A']:.2f} ({b3['Rule A'][0]:.2f} to {b3['Rule A'][1]:.2f}), Rule B {fig['step3_golden']['Rule B']:.2f} ({b3['Rule B'][0]:.2f} to {b3['Rule B'][1]:.2f}), Rule C {fig['step3_golden']['Rule C']:.2f} ({b3['Rule C'][0]:.2f} to {b3['Rule C'][1]:.2f}).",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.4,
    )

    # --- SLIDE 5: Falsification and 64-Variant Sensitivity ---
    s5 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s5, prs,
        "Archive Diagnostics and Model-Family Stability",
        "All 64 Estimator Combinations Hold Rule B (2.88x Clearance-to-Spread) and Outperform Shortcuts 5.5x to 18.5x",
        5,
    )
    img5 = _chart_slide5_variants(fig)
    s5.shapes.add_picture(io.BytesIO(img5), Inches(0.45), Inches(1.18), width=Inches(7.05))

    fal = fig["falsification"]
    rows5 = [
        ["Golden Chain (MMPP + s^2 + CUSUM)", f"{fal['F1_gold']:.4f}", f"{fal['F2_gold_sf_rmse']:.4f}", f"+{fal['F3_gold_lead_sd']:.3f}", f"{fal['composite_golden']:.2f}", "1.0x"],
        ["S1 Shortcut (LOCF / CTMC)", f"{fal['F1_rival_locf']:.4f}", f"{fal['F2_gold_sf_rmse']:.4f}", f"+{fal['F3_gold_lead_sd']:.3f}", f"{fal['composite_S1']:.2f}", f"{fal['ratio_S1']:.1f}x"],
        ["S2 Shortcut (N*(1-e) Accuracy)", f"{fal['F1_gold']:.4f}", f"{fal['F2_rival_acc_rmse']:.4f}", f"+{fal['F3_gold_lead_sd']:.3f}", f"{fal['composite_S2']:.2f}", f"{fal['ratio_S2']:.1f}x"],
        ["S3 Shortcut (Peak Hour-of-Week z)", f"{fal['F1_gold']:.4f}", f"{fal['F2_gold_sf_rmse']:.4f}", f"{fal['F3_rival_pkz_sd']:.3f}", f"{fal['composite_S3']:.2f}", f"{fal['ratio_S3']:.1f}x"],
        ["Combined Reflex Shortcuts", f"{fal['F1_rival_locf']:.4f}", f"{fal['F2_rival_acc_rmse']:.4f}", f"{fal['F3_rival_pkz_sd']:.3f}", f"{fal['composite_reflex']:.2f}", f"{fal['ratio_reflex']:.1f}x"],
    ]
    _add_table(
        s5, 7.62, 1.24, 5.20, 2.55,
        ["Specification", "F1 (0.518)", "F2 RMSE", "F3 (+2.80)", "Err", "Ratio"],
        rows5, [1.85, 0.72, 0.72, 0.75, 0.56, 0.60],
        font_size=7.9, hi_row=0, right_cols={1, 2, 3, 4, 5},
    )
    rob = fig["robustness"]
    _add_callout_box(
        s5, 7.62, 3.96, 5.20, 2.90,
        "Clearance Margin and Perturbation Audit",
        [
            f"64-variant Cartesian battery (4 MMPP x 4 concordance/curve x 4 onset variants): {rob['variants_matching_call']}/{rob['variants_total']} adopt Rule B with zero ceiling crossings on Keep Current, Rule A, or Rule B.",
            f"Clearance margin: Rule B clears AUD 50.00 M by AUD {rob['nearest_clearance_aud_m']:.2f} M against a maximum 64-variant deviation of AUD {rob['max_variant_spread_3dp']:.3f} M ({rob['margin_to_spread_ratio']:.2f}x).",
            f"Layer forcing perturbations (+/-20% applied independently to L1, L2, and L3): {rob['forcing_perturbations_holding']}/{rob['forcing_perturbations_total']} preserve Rule B (Rule B range AUD 41.15 M to AUD 49.47 M < AUD 50.00 M).",
        ],
        bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=8.5,
    )

    # --- SLIDE 6: Tempting Wrong Approaches Audit ---
    s6 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s6, prs,
        "Independence and Shortcut Failure Audit",
        "Each Single-Step Shortcut Flips the Call to a Different Wrong Option Across the AUD 50.00 M Ceiling",
        6,
    )
    rt = fig["routes"]
    audit_rows = [
        ["Golden (MMPP + (1-2e)^2 + CUSUM)", f"{fig['combine_totals']['Keep Current']:.2f}", f"{fig['combine_totals']['Rule A']:.2f}", f"{fig['combine_totals']['Rule B']:.2f}", f"{fig['combine_totals']['Rule C']:.2f}", "Rule B", "Passes F1, F2, F3 (err 1.58)"],
        ["Drop Step 1 only (Forward-Fill LOCF)", f"{rt['S1_dropped']['totals']['Keep Current']:.2f}", f"{rt['S1_dropped']['totals']['Rule A']:.2f}", f"{rt['S1_dropped']['totals']['Rule B']:.2f}", f"{rt['S1_dropped']['totals']['Rule C']:.2f}", rt["S1_dropped"]["call"], "Refuted by F1 (0.5181 vs 0.0000)"],
        ["Drop Step 1 only (Non-Info CTMC)", f"{rt['S1_ctmc_dropped']['totals']['Keep Current']:.2f}", f"{rt['S1_ctmc_dropped']['totals']['Rule A']:.2f}", f"{rt['S1_ctmc_dropped']['totals']['Rule B']:.2f}", f"{rt['S1_ctmc_dropped']['totals']['Rule C']:.2f}", rt["S1_ctmc_dropped"]["call"], "Refuted by F1 (0.5181 vs 0.0000)"],
        ["Drop Step 2 only (Accuracy N*(1-e))", f"{rt['S2_dropped']['totals']['Keep Current']:.2f}", f"{rt['S2_dropped']['totals']['Rule A']:.2f}", f"{rt['S2_dropped']['totals']['Rule B']:.2f}", f"{rt['S2_dropped']['totals']['Rule C']:.2f}", rt["S2_dropped"]["call"], "Refuted by F2 RMSE (0.0701 vs 0.0120)"],
        ["Drop Step 3 only (Peak Hour-of-Week z)", f"{rt['S3_dropped']['totals']['Keep Current']:.2f}", f"{rt['S3_dropped']['totals']['Rule A']:.2f}", f"{rt['S3_dropped']['totals']['Rule B']:.2f}", f"{rt['S3_dropped']['totals']['Rule C']:.2f}", rt["S3_dropped"]["call"], "Refuted by F3 lead (+2.804 vs 0.000)"],
        ["Combined Reflex (LOCF + N*(1-e) + Peak-z)", f"{rt['reflex']['totals']['Keep Current']:.2f}", f"{rt['reflex']['totals']['Rule A']:.2f}", f"{rt['reflex']['totals']['Rule B']:.2f}", f"{rt['reflex']['totals']['Rule C']:.2f}", rt["reflex"]["call"], "Fails F1, F2, F3 (err 29.25, 18.5x)"],
        ["Direct Face-Value (Raw Share + N + Alert)", f"{rt['direct']['totals']['Keep Current']:.2f}", f"{rt['direct']['totals']['Rule A']:.2f}", f"{rt['direct']['totals']['Rule B']:.2f}", f"{rt['direct']['totals']['Rule C']:.2f}", rt["direct"]["call"], "Fails F1, F2, F3 (err 30.26)"],
        ["Strict Cutoff Route (rev>=4, drop e>0.35, z>=4.5)", f"{rt['cutoff']['totals']['Keep Current']:.2f}", f"{rt['cutoff']['totals']['Rule A']:.2f}", f"{rt['cutoff']['totals']['Rule B']:.2f}", f"{rt['cutoff']['totals']['Rule C']:.2f}", rt["cutoff"]["call"], "Truncates sleeper wallets and onsets"],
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
            f"Three distinct single-drop wrong options: omitting Step 1 picks {rt['S1_dropped']['call']} (48.43 M); omitting Step 2 picks {rt['S2_dropped']['call']} (Rule B pushed to 52.06 M); omitting Step 3 picks {rt['S3_dropped']['call']} (46.46 M).",
            f"Fixing any single layer alone from the reflex baseline leaves the call wrong: fixing S1 alone still picks {rt['S1_fixed_alone']['call']} (44.44 M), fixing S2 alone picks {rt['S2_fixed_alone']['call']} (48.60 M), and fixing S3 alone picks {rt['S3_fixed_alone']['call']} (40.12 M).",
        ],
        bg_color=BG_CORAL, border_color=CORAL, title_color=CORAL, font_size=8.9,
    )

    # --- SLIDE 7: FY2027/28 Operational Deployment Controls ---
    s7 = prs.slides.add_slide(blank_layout)
    _add_chrome(
        s7, prs,
        "Implementation Governance | 1 July 2027 Cutover",
        "Rule B Cutover Controls: 33,500 Annual Alerts With Quarterly F1 to F3 Diagnostic Triggers",
        7,
    )
    _add_callout_box(
        s7, 0.5, 1.24, 3.92, 4.15,
        "1. Persistent-Wallet Velocity Caps",
        [
            "Outbound Remittance: enforce 74% velocity cap mitigation on monitored wallets (3,400 FY28 wallets; true occupancy 29.70%).",
            "Gig Payout: enforce 70% velocity cap mitigation (3,200 FY28 wallets; true occupancy 25.19%).",
            "PayID P2P (22% cap) and QR Merchant (18% cap): retain lighter friction caps where true mule occupancy stays near 10%.",
            "Quarterly pKYC audit: track 90-day next-review arrival contrast (F1) across rails to catch sleeper surveillance drift.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.8,
    )
    _add_callout_box(
        s7, 4.70, 1.24, 3.92, 4.15,
        "2. Scam/ATO Retraining Pipeline",
        [
            "Provision 22,500 Dedicated Forensic Desk labels (e_hat = 4.05%, s^2 = 0.8444) plus 9,000 Partner Bank Exchange labels (e_hat = 11.11%, s^2 = 0.6050).",
            "Defer Customer App Crowd-Report ingestion (e_hat = 40.21%, s^2 = 0.0383) until app verification cuts label flip error below 15%.",
            "Deliver 24,445 effective information-equivalent labels (34.69% projected miss rate, AUD 20.82 M leakage on AUD 60.0 M exposure).",
            "Quarterly QA: run dual-reviewer concordance audits (3,600 pairs/feed) and single-feed shadow checks (F2).",
        ],
        bg_color=BG_LIGHT, border_color=TEAL, title_color=NAVY, font_size=8.8,
    )
    _add_callout_box(
        s7, 8.90, 1.24, 3.93, 4.15,
        "3. Entry-Rail Circuit Breakers",
        [
            "Arm real-time entry circuit breakers (80% origin interception) on Outbound Remittance and Gig Payout ahead of 1 July 2027.",
            "Baseline minute-level gross flows against rolling 168-hour AEST hour-of-week load norms rather than flat 24/7 thresholds.",
            "Trigger pre-escalation alerts on sustained >= 2.0 SD entry bursts before downstream QR Merchant cash-out fan-in peaks 4 to 8 minutes later.",
            "Retain 15% secondary interception on transit sinks; verify pre-alert lead contrast (F3) monthly.",
        ],
        bg_color=BG_LIGHT, border_color=NAVY, title_color=NAVY, font_size=8.8,
    )
    _add_callout_box(
        s7, 0.5, 5.58, 12.33, 1.26,
        f"Governance Sign-Off and Alert Capacity ({WD.PERSONAS['ops'][0]}, {WD.PERSONAS['cro'][0]}, {WD.PERSONAS['chair'][0]})",
        [
            "Investigator workload: Rule B requires 33,500 estimated annual alerts (12,700 fewer than Rule C's 46,200 alerts, a 27.5% alert-load reduction) while keeping AUD 4.69 M safeguarding headroom below AUD 50.00 M.",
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
    _d1, _d1u, d2, d3, _ctrl, _p = RES.load_pack(WD.TARGET_DIR)

    if os.path.isdir(WD.GOLDEN_DIR):
        shutil.rmtree(WD.GOLDEN_DIR)
    os.makedirs(WD.GOLDEN_DIR, exist_ok=True)

    csv_p = _write_golden_csv(WD.GOLDEN_DIR, fig)
    pptx_p = _write_golden_pptx(WD.GOLDEN_DIR, fig, d2, d3)

    fallback = {fname: m_dt for fname, (_, m_dt) in WD.GOLDEN_STAMPS.items()}
    postprocess.own_mtimes(WD.GOLDEN_DIR, fallback)

    files = sorted(os.listdir(WD.GOLDEN_DIR))
    expected = sorted(WD.GOLDEN_FILES.values())
    assert files == expected, f"Golden dir mismatch: {files} vs {expected}"
    print(f"Built golden deliverables: {csv_p} and {pptx_p}")
    return csv_p, pptx_p


if __name__ == "__main__":
    build_deliverables()
