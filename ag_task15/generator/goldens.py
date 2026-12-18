#!/usr/bin/env python3
"""ag_task15/generator/goldens.py -- Golden Deliverables Builder for Klangwerk Audio GmbH (Pass 2).

Produces the three deliverables requested in ag_task15/prompt.txt under <out>/golden/ and
cuts <out>/golden.zip via postprocess.zip_folder:
  1. klangwerk_fy2027_unit_economics.csv (clean domain-native schema; zero grading-band columns!)
  2. klangwerk_fy2027_option_sizing.xlsx (live Excel formulas + cached <v> values + Excel dialect)
  3. klangwerk_fy2027_roadmap_brief.html (self-contained executive HTML brief with strict SVG escaping)
"""
import csv
import datetime as dt
import html as html_lib
import math
import os
import re
import sys
import zipfile
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import corelib  # noqa: E402
import postprocess  # noqa: E402

ORG = "Klangwerk Audio GmbH"
AUTHOR = "Katharina Hofer"
REVIEWER = "Hannah Gruber"


def _compute_golden_bundle(world=None):
    """Compute exact figures from core.py (single source of truth)."""
    spec, world_out, info = core.build_spec(core.PRIMARY_SEED)
    if world is None:
        world = world_out
    g_s1, g_s2, g_s3 = info["g_s1"], info["g_s2"], info["g_s3"]
    r_s1, r_s2, r_s3 = info["r_s1"], info["r_s2"], info["r_s3"]
    d_s1, d_s2, d_s3 = info["d_s1"], info["d_s2"], info["d_s3"]
    gold_c, gold_m = info["gold_c"], info["gold_m"]

    sh = world["shelf"]
    a_cas, s_cas, q_cas = core._fit_cascade_from_agg(sh["tpl_impr"], sh["tpl_starts"], variant="pure_cascade_mle")
    a_pbm, g_pbm, pbm_r2 = core._fit_pbm_from_agg(sh["tpl_impr"], sh["tpl_starts"])

    c_cfg = core.OPTIONS["Commuter_Audio_Companion"]
    inc_st_c = c_cfg["fy27_shelf_sessions"] * (g_s2["comp_inc_starts_pp"] / 100.0)
    dmf_c = c_cfg["fy27_shelf_sessions"] * float(g_s2["comp_starts_by_g"][0] - g_s2["base_starts_by_g"][0])
    doth_c = c_cfg["fy27_shelf_sessions"] * float(
        np.sum(g_s2["comp_starts_by_g"][1:]) - np.sum(g_s2["base_starts_by_g"][1:])
    )
    shelf_rev_c = inc_st_c * c_cfg["net_rev_per_inc_start_eur"]
    shelf_roy_c = max(0.0, dmf_c) * c_cfg["royalty_per_frontlist_start_eur"] + max(0.0, doth_c) * c_cfg["royalty_per_other_start_eur"]
    ret_rev_c = c_cfg["retained_std_sub_months"] * core.STD_MONTHLY_EX_VAT_EUR
    ret_roy_c = c_cfg["retained_std_sub_months"] * g_s3["cap3_redemption_rate"] * core.CREDIT_REDEMPTION_ROYALTY_EUR

    s_cfg = core.OPTIONS["Frontlist_Spotlight_Shelf"]
    inc_st_s = s_cfg["fy27_shelf_sessions"] * (g_s2["spot_inc_starts_pp"] / 100.0)
    dmf_s = s_cfg["fy27_shelf_sessions"] * float(g_s2["spot_starts_by_g"][0] - g_s2["base_starts_by_g"][0])
    doth_s = s_cfg["fy27_shelf_sessions"] * float(
        np.sum(g_s2["spot_starts_by_g"][1:]) - np.sum(g_s2["base_starts_by_g"][1:])
    )
    gross_rev_s = inc_st_s * s_cfg["net_rev_per_inc_start_eur"]
    gross_roy_s = max(0.0, dmf_s) * s_cfg["royalty_per_frontlist_start_eur"] + max(0.0, doth_s) * s_cfg["royalty_per_other_start_eur"]

    r_cfg = core.OPTIONS["Rollover_Credit_Plus"]
    gross_rev_r = r_cfg["retention_rev_lift_eur"]
    gross_roy_r = g_s3["rollover_inc_royalty_eur"]

    p_cfg = core.OPTIONS["Podcast_AdFree_Club"]
    gross_rev_p = p_cfg["gross_incremental_rev_eur"]
    gross_roy_p = gross_rev_p * p_cfg["creator_rev_share"]

    b_cfg = core.OPTIONS["Unlimited_Backlist_Pass"]
    gross_rev_b = g_s1["backlist_inc_rev_yr_eur"]
    gross_roy_b = g_s1["backlist_inc_royalty_yr_eur"]

    # Step 1 exact 65/35 expected-value baseline & counterfactual breakdown by publisher group
    H = world["H_user_pub"]
    fee = world["fee_ex_vat"]
    uc0, pay0, fl0 = core._settle_royalties(H, fee)
    pr0 = core._settle_pro_rata(H, fee)
    hrs0 = H.sum(axis=0)
    elig_mask = H.sum(axis=1) >= b_cfg["eligible_heavy_min_hrs_mo"]
    n_elig = int(np.sum(elig_mask))
    n_optin = n_elig * b_cfg["eligible_uptake_rate"]
    w_opt = np.where(elig_mask, b_cfg["eligible_uptake_rate"], 0.0)
    w_base = 1.0 - w_opt
    H_opt = H.copy()
    H_opt[:, 0] *= (1.0 + b_cfg["frontlist_hours_shift_mult"])
    H_opt[:, 1] *= (1.0 + b_cfg["backlist_hours_uplift_mult"])
    H_opt[:, 2] *= (1.0 + b_cfg["backlist_hours_uplift_mult"])
    fee_opt = fee + b_cfg["addon_monthly_ex_vat_eur"]
    hrs1 = np.sum(w_base[:, None] * H + w_opt[:, None] * H_opt, axis=0)
    uc_b_u = (core.ROYALTY_POOL_SHARE * fee / np.maximum(H.sum(axis=1), 1e-9))[:, None] * H
    uc_o_u = (core.ROYALTY_POOL_SHARE * fee_opt / np.maximum(H_opt.sum(axis=1), 1e-9))[:, None] * H_opt
    uc1 = np.sum(w_base[:, None] * uc_b_u + w_opt[:, None] * uc_o_u, axis=0)
    pay1 = core._settle_expected_backlist_pass(H, fee, "user_centric_greater_of")

    # Exact figure bands matching corelib.py (BAND_ROOM widened to 3% floor; H29 floor/ceil)
    bands = {}
    for fg in spec["figures"]:
        g_v = float(fg["golden"])
        vals = [g_v] + [float(x) for x in fg["family"]]
        f_lo, f_hi = min(vals), max(vals)
        raw_lo = f_lo - corelib.BAND_ROOM * (f_hi - f_lo)
        raw_hi = f_hi + corelib.BAND_ROOM * (f_hi - f_lo)
        lo = min(raw_lo, g_v - corelib.BAND_FLOOR * abs(g_v))
        hi = max(raw_hi, g_v + corelib.BAND_FLOOR * abs(g_v))
        bands[fg["id"]] = (math.floor(lo * 100.0) / 100.0, math.ceil(hi * 100.0) / 100.0)

    options_table = [
        {
            "option": "Commuter_Audio_Companion",
            "upfront_eur": c_cfg["upfront_cost_eur"],
            "gross_rev_eur": shelf_rev_c + ret_rev_c,
            "inc_royalty_eur": shelf_roy_c + ret_roy_c,
            "gross_margin_pct": 100.0 * gold_m["Commuter_Audio_Companion"],
            "net_contrib_eur": gold_c["Commuter_Audio_Companion"],
            "meets_cap": True,
            "meets_margin": gold_m["Commuter_Audio_Companion"] >= core.MARGIN_FLOOR,
            "decision": "FUND (Rank 1 Eligible)",
            "shelf_rev_eur": shelf_rev_c,
            "shelf_roy_eur": shelf_roy_c,
            "ret_rev_eur": ret_rev_c,
            "ret_roy_eur": ret_roy_c,
            "inc_starts": inc_st_c,
            "delta_mf_starts": dmf_c,
            "delta_oth_starts": doth_c,
        },
        {
            "option": "Podcast_AdFree_Club",
            "upfront_eur": p_cfg["upfront_cost_eur"],
            "gross_rev_eur": gross_rev_p,
            "inc_royalty_eur": gross_roy_p,
            "gross_margin_pct": 100.0 * gold_m["Podcast_AdFree_Club"],
            "net_contrib_eur": gold_c["Podcast_AdFree_Club"],
            "meets_cap": True,
            "meets_margin": gold_m["Podcast_AdFree_Club"] >= core.MARGIN_FLOOR,
            "decision": "ELIGIBLE (Rank 2)",
        },
        {
            "option": "Rollover_Credit_Plus",
            "upfront_eur": r_cfg["upfront_cost_eur"],
            "gross_rev_eur": gross_rev_r,
            "inc_royalty_eur": gross_roy_r,
            "gross_margin_pct": 100.0 * gold_m["Rollover_Credit_Plus"],
            "net_contrib_eur": gold_c["Rollover_Credit_Plus"],
            "meets_cap": True,
            "meets_margin": gold_m["Rollover_Credit_Plus"] >= core.MARGIN_FLOOR,
            "decision": "ELIGIBLE (Rank 3)",
        },
        {
            "option": "Frontlist_Spotlight_Shelf",
            "upfront_eur": s_cfg["upfront_cost_eur"],
            "gross_rev_eur": gross_rev_s,
            "inc_royalty_eur": gross_roy_s,
            "gross_margin_pct": 100.0 * gold_m["Frontlist_Spotlight_Shelf"],
            "net_contrib_eur": gold_c["Frontlist_Spotlight_Shelf"],
            "meets_cap": True,
            "meets_margin": gold_m["Frontlist_Spotlight_Shelf"] >= core.MARGIN_FLOOR,
            "decision": "ELIGIBLE (Rank 4)",
            "inc_starts": inc_st_s,
            "delta_mf_starts": dmf_s,
            "delta_oth_starts": doth_s,
        },
        {
            "option": "Unlimited_Backlist_Pass",
            "upfront_eur": b_cfg["upfront_cost_eur"],
            "gross_rev_eur": gross_rev_b,
            "inc_royalty_eur": gross_roy_b,
            "gross_margin_pct": 100.0 * gold_m["Unlimited_Backlist_Pass"],
            "net_contrib_eur": gold_c["Unlimited_Backlist_Pass"],
            "meets_cap": True,
            "meets_margin": gold_m["Unlimited_Backlist_Pass"] >= core.MARGIN_FLOOR,
            "decision": "DISQUALIFIED (Margin < 42.0%)",
        },
    ]

    return {
        "spec": spec,
        "world": world,
        "info": info,
        "bands": bands,
        "options_table": options_table,
        "cascade": {"a": a_cas, "s": s_cas, "q": q_cas},
        "pbm": {"a": a_pbm, "gamma": g_pbm, "r2": pbm_r2},
        "s1_detail": {
            "hrs0_mo": hrs0, "uc0_mo": uc0, "pay0_mo": pay0, "pr0_mo": pr0, "fl0": fl0,
            "hrs1_mo": hrs1, "uc1_mo": uc1, "pay1_mo": pay1,
            "n_elig": n_elig, "n_optin": n_optin,
        },
    }


def _write_csv_deliverable(path, bundle):
    """Write clean domain-native CSV (NO internal F1a..F3c codes or grading-band columns!)."""
    info = bundle["info"]
    g_s1, g_s2, g_s3 = info["g_s1"], info["g_s2"], info["g_s3"]
    world = bundle["world"]

    rows = []
    for row in bundle["options_table"]:
        rows.append([
            "OPTION_SIZING",
            row["option"],
            "fy2027_net_incremental_contribution",
            f"{row['net_contrib_eur'] * 1e-3:.2f}",
            "EUR_k",
            f"{row['gross_rev_eur'] * 1e-3:.2f}",
            f"{row['inc_royalty_eur'] * 1e-3:.2f}",
            f"{row['upfront_eur'] * 1e-3:.2f}",
            f"{row['gross_margin_pct']:.2f}",
            "YES" if row["meets_margin"] else "NO",
            row["decision"],
        ])

    driver_rows = [
        ("ROYALTY_POOL", "Major_Frontlist", "fy26_post_transfer_annualized_royalty",
         g_s1["fy26_mf_royalty_yr_eur"] * 1e-3, "EUR_k",
         "Post-April-2026 annualized Major_Frontlist payout under User-Centric + Greater-Of"),
        ("ROYALTY_POOL", "Unlimited_Backlist_Pass", "backlist_pass_incremental_royalty",
         g_s1["backlist_inc_royalty_yr_eur"] * 1e-3, "EUR_k",
         "FY2027 incremental publisher royalty cost under 65% expected uptake"),
        ("ROYALTY_POOL", "Unlimited_Backlist_Pass", "backlist_pass_gross_margin_pct",
         g_s1["backlist_gross_margin_pct"], "pct",
         "FY2027 incremental gross contribution margin (below 42.0% binding floor)"),
        ("HOME_SHELF", "Commuter_Audio_Companion", "companion_incremental_starts_lift_pp",
         g_s2["comp_inc_starts_pp"], "pp",
         "Cascading Home-Shelf incremental start conversion lift vs FY2026 baseline shelf"),
        ("HOME_SHELF", "Frontlist_Spotlight_Shelf", "spotlight_incremental_starts_lift_pp",
         g_s2["spot_inc_starts_pp"], "pp",
         "Cascading Home-Shelf incremental start conversion lift vs FY2026 baseline shelf"),
        ("HOME_SHELF", "Frontlist_Spotlight_Shelf", "spotlight_major_frontlist_share_pct",
         g_s2["spot_frontlist_share_pct"], "pct",
         "Share of Frontlist_Spotlight_Shelf starts captured by Major_Frontlist titles"),
        ("CREDIT_WALLET", "Rollover_Credit_Plus", "cap9_steady_state_expiry_rate_pct",
         g_s3["exp_rate_cap9_pct"], "pct",
         "Periodic steady-state STANDARD_AT credit expiry rate under 9-month FIFO cap"),
        ("CREDIT_WALLET", "Rollover_Credit_Plus", "rollover_unlocked_credits_per_year_k",
         g_s3["unlocked_credits_yr"] * 1e-3, "credits_k_per_yr",
         "Annualized additional paid credits unlocked moving expiry cap from 3 to 9 months"),
        ("CREDIT_WALLET", "Rollover_Credit_Plus", "rollover_incremental_royalty",
         g_s3["rollover_inc_royalty_eur"] * 1e-3, "EUR_k",
         "Annualized incremental publisher credit-redemption royalty at EUR 6.45 per credit"),
    ]
    for sec, ent, mid, val, unit, note in driver_rows:
        rows.append([sec, ent, mid, f"{val:.2f}", unit, "", "", "", "", "", note])

    diag_rows = [
        ("RECONCILIATION", "Post_Transfer_Statements", "post_transfer_stmt_rmse_eur_k_mo",
         g_s1["stmt_rmse_k"], "EUR_k_per_mo", "Post-transfer Apr-Sep 2026 monthly statement RMSE vs EUR 17.32k pro-rata"),
        ("RECONCILIATION", "Home_Shelf_Slot2_Contrast", "slot2_original_ratio_mf_vs_indie",
         world["shelf"]["cascade_slot2_ratio"], "ratio", "Observed Slot-2 Original_Studio start ratio under Frontlist vs Indie Slot 1"),
        ("RECONCILIATION", "Credit_Wallet_Cap3", "cap3_observed_expiry_rate_pct",
         world["wallet"]["obs_cap3_exp_pct"], "pct", "Observed steady-state cap=3 credit expiry across active STANDARD_AT accounts"),
        ("RECONCILIATION", "Credit_Wallet_Cap3", "wallet_demand_median_fano",
         world["wallet"]["fano_median"], "ratio", "Median user variance-to-mean ratio across 24 reconstructed months"),
    ]
    for sec, ent, mid, val, unit, note in diag_rows:
        rows.append([sec, ent, mid, f"{val:.3f}" if unit == "ratio" else f"{val:.2f}", unit, "", "", "", "", "", note])

    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "section", "entity", "metric_name", "value", "unit",
            "gross_rev_eur_k", "inc_royalty_eur_k", "upfront_cost_eur_k",
            "gross_margin_pct", "meets_42pct_floor", "notes",
        ])
        w.writerows(rows)


def _inject_cached_values(xlsx_path, cache_map):
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    new_items = []
    for name, data in items:
        m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", name)
        if m and int(m.group(1)) in cache_map:
            cmap = cache_map[int(m.group(1))]
            s = data.decode("utf-8")
            for cref, (val, is_str) in cmap.items():
                pat = re.compile(
                    r'(<c r="' + re.escape(cref) + r'"[^>]*>)(<f[^>]*>.*?</f>)(?:<v>.*?</v>)?(</c>)',
                    re.S,
                )
                def _repl(match, _v=val, _is_str=is_str):
                    open_tag, f_tag, close_tag = match.group(1), match.group(2), match.group(3)
                    if _is_str:
                        if ' t="' not in open_tag:
                            open_tag = open_tag[:-1] + ' t="str">'
                        else:
                            open_tag = re.sub(r' t="[^"]*"', ' t="str"', open_tag)
                        v_txt = html_lib.escape(str(_v))
                    else:
                        open_tag = re.sub(r' t="[^"]*"', '', open_tag)
                        v_txt = repr(float(_v))
                    return f"{open_tag}{f_tag}<v>{v_txt}</v>{close_tag}"
                s_new, n_sub = pat.subn(_repl, s, count=1)
                assert n_sub == 1, f"Failed to cache formula cell {name}!{cref}"
                s = s_new
            data = s.encode("utf-8")
        new_items.append((name, data))
    with zipfile.ZipFile(xlsx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in new_items:
            zout.writestr(name, data)


def _write_xlsx_deliverable(path, bundle):
    """Build executive live-formula Excel workbook (domain-native labels, zero benchmark jargon!)."""
    wb = openpyxl.Workbook()
    info = bundle["info"]
    world = bundle["world"]
    g_s1, g_s2, g_s3 = info["g_s1"], info["g_s2"], info["g_s3"]
    r_s1, r_s2, r_s3 = info["r_s1"], info["r_s2"], info["r_s3"]
    d_s3 = info["d_s3"]
    s1d = bundle["s1_detail"]
    cas = bundle["cascade"]
    pbm = bundle["pbm"]

    F_TITLE = Font(name="Calibri", size=14, bold=True, color="1B2A38")
    F_SUB = Font(name="Calibri", size=10, italic=True, color="4A5D6E")
    F_SEC = Font(name="Calibri", size=11, bold=True, color="0F4C5C")
    F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    F_BODY = Font(name="Calibri", size=10, color="1F2933")
    F_BOLD = Font(name="Calibri", size=10, bold=True, color="1F2933")
    F_WIN = Font(name="Calibri", size=10, bold=True, color="0B5345")
    F_BAD = Font(name="Calibri", size=10, bold=True, color="922B21")
    F_NOTE = Font(name="Calibri", size=9, italic=True, color="52606D")

    FILL_HDR = PatternFill("solid", fgColor="1B3A4B")
    FILL_SUB = PatternFill("solid", fgColor="EAF2F5")
    FILL_WIN = PatternFill("solid", fgColor="D9EFE8")
    FILL_BAD = PatternFill("solid", fgColor="FADBD8")
    FILL_ZEBRA = PatternFill("solid", fgColor="F7F9FA")

    THIN = Side(style="thin", color="CBD2D9")
    MED = Side(style="medium", color="1B3A4B")
    B_CELL = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    B_TOT = Border(top=THIN, bottom=MED, left=THIN, right=THIN)

    FMT_EUR0 = "#,##0"
    FMT_EURK = "#,##0.0"
    FMT_EUR2 = "#,##0.00"
    FMT_PCT1 = "0.0%"
    FMT_PCT2 = "0.00%"
    FMT_INT = "#,##0"
    FMT_DEC4 = "0.0000"

    cache = {1: {}, 2: {}, 3: {}, 4: {}, 5: {}}

    def put(ws, s_idx, row, col, val, fmt=None, font=F_BODY, fill=None, align="left", border=B_CELL, cached=None):
        c = ws.cell(row=row, column=col, value=val)
        c.font = font
        if fill:
            c.fill = fill
        if border:
            c.border = border
        if fmt:
            c.number_format = fmt
        c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=(align == "left"))
        if isinstance(val, str) and val.startswith("="):
            assert cached is not None, f"Formula cell sheet {s_idx} R{row}C{col} missing cached value"
            cref = f"{get_column_letter(col)}{row}"
            cache[s_idx][cref] = (cached, isinstance(cached, str))
        return c

    ws1 = wb.active
    ws1.title = "Roadmap Decision"
    ws2 = wb.create_sheet("Royalty Pool Settlement")
    ws3 = wb.create_sheet("Home Shelf Attribution")
    ws4 = wb.create_sheet("Credit Wallet Rollover")
    ws5 = wb.create_sheet("Commercial Inputs")

    # TAB 5: Commercial Inputs
    put(ws5, 5, 1, 1, "Klangwerk Audio GmbH - FY2027 Pinned Commercial Inputs and Governance Rules", font=F_TITLE, border=None)
    put(ws5, 5, 2, 1, "As of 30 September 2026 | Currency: EUR (ex-10% Austrian audiobook VAT under Section 10(2) UStG) | FY2027: 2026-10-01 to 2027-09-30", font=F_SUB, border=None)
    for col, h in enumerate(["Parameter", "Value", "Unit", "Source Document"], 1):
        put(ws5, 5, 4, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    inputs_rows = [
        ("FY2027 Upfront Cash Cap", core.UPFRONT_CAP_EUR, "EUR", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Binding Gross Contribution Margin Floor", core.MARGIN_FLOOR, "Ratio", "fy2027_product_proposals_email.txt", FMT_PCT1),
        ("Austrian Reduced Audiobook VAT", core.AUSTRIAN_AUDIOBOOK_VAT, "Ratio", "publisher_licensing_agreement.pdf Sec. 1", FMT_PCT1),
        ("STANDARD_AT Monthly Price (Gross)", core.STD_MONTHLY_GROSS_EUR, "EUR/mo", "subscribers_2025_2026.csv / Agreement Sec. 1", FMT_EUR2),
        ("STANDARD_AT Monthly Price (ex-VAT)", "=B8/(1+B7)", "EUR/mo", "Computed: Gross / (1 + VAT)", FMT_EUR2),
        ("PLUS_AT Monthly Price (Gross)", core.PLUS_MONTHLY_GROSS_EUR, "EUR/mo", "subscribers_2025_2026.csv / Agreement Sec. 1", FMT_EUR2),
        ("PLUS_AT Monthly Price (ex-VAT)", "=B10/(1+B7)", "EUR/mo", "Computed: Gross / (1 + VAT)", FMT_EUR2),
        ("User-Centric Listening Royalty Pool Share", core.ROYALTY_POOL_SHARE, "Ratio", "publisher_licensing_agreement.pdf Sec. 3", FMT_PCT1),
        ("Major_Frontlist Contractual Minimum", core.FLOOR_MAJOR_FRONTLIST_EUR_HR, "EUR/hr", "publisher_licensing_agreement.pdf Sec. 3", FMT_EUR2),
        ("Major_Backlist Contractual Minimum", core.FLOOR_MAJOR_BACKLIST_EUR_HR, "EUR/hr", "publisher_licensing_agreement.pdf Sec. 3", FMT_EUR2),
        ("Credit-Gated Audiobook Redemption Fee", core.CREDIT_REDEMPTION_ROYALTY_EUR, "EUR/credit", "publisher_licensing_agreement.pdf Sec. 4", FMT_EUR2),
        ("Active Paid Subscribers (Total)", world["n_users"], "Subscribers", "subscribers_2025_2026.csv", FMT_INT),
        ("Active STANDARD_AT Subscribers", world["n_std"], "Subscribers", "subscribers_2025_2026.csv / credit_wallet_monthly", FMT_INT),
        ("Projected FY2027 Home-Shelf Sessions", core.OPTIONS["Commuter_Audio_Companion"]["fy27_shelf_sessions"], "Sessions", "fy2027_product_proposals_email.txt", FMT_INT),
        ("Net ex-VAT Revenue per Incremental Start", core.OPTIONS["Commuter_Audio_Companion"]["net_rev_per_inc_start_eur"], "EUR/start", "fy2027_product_proposals_email.txt", FMT_EUR2),
        ("Incremental Royalty per Frontlist Start", core.OPTIONS["Commuter_Audio_Companion"]["royalty_per_frontlist_start_eur"], "EUR/start", "fy2027_product_proposals_email.txt", FMT_EUR2),
        ("Incremental Royalty per Non-Frontlist Start", core.OPTIONS["Commuter_Audio_Companion"]["royalty_per_other_start_eur"], "EUR/start", "fy2027_product_proposals_email.txt", FMT_EUR2),
        ("Companion Retained STANDARD_AT Sub-Months", core.OPTIONS["Commuter_Audio_Companion"]["retained_std_sub_months"], "Sub-months", "fy2027_product_proposals_email.txt", FMT_INT),
        ("Backlist Pass Monthly Add-on (ex-VAT)", core.OPTIONS["Unlimited_Backlist_Pass"]["addon_monthly_ex_vat_eur"], "EUR/mo", "fy2027_product_proposals_email.txt (EUR 4.95 gross)", FMT_EUR2),
        ("Backlist Pass Retained Base Revenue (ex-VAT)", core.OPTIONS["Unlimited_Backlist_Pass"]["retained_base_rev_eur"], "EUR/yr", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Rollover_Credit_Plus Retained Revenue (ex-VAT)", core.OPTIONS["Rollover_Credit_Plus"]["retention_rev_lift_eur"], "EUR/yr", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Podcast_AdFree_Club Gross Revenue (ex-VAT)", core.OPTIONS["Podcast_AdFree_Club"]["gross_incremental_rev_eur"], "EUR/yr", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Podcast_AdFree_Club Creator Revenue Share", core.OPTIONS["Podcast_AdFree_Club"]["creator_rev_share"], "Ratio", "fy2027_product_proposals_email.txt", FMT_PCT1),
        ("Upfront Cost - Commuter_Audio_Companion", core.OPTIONS["Commuter_Audio_Companion"]["upfront_cost_eur"], "EUR", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Upfront Cost - Podcast_AdFree_Club", core.OPTIONS["Podcast_AdFree_Club"]["upfront_cost_eur"], "EUR", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Upfront Cost - Rollover_Credit_Plus", core.OPTIONS["Rollover_Credit_Plus"]["upfront_cost_eur"], "EUR", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Upfront Cost - Frontlist_Spotlight_Shelf", core.OPTIONS["Frontlist_Spotlight_Shelf"]["upfront_cost_eur"], "EUR", "fy2027_product_proposals_email.txt", FMT_EUR0),
        ("Upfront Cost - Unlimited_Backlist_Pass", core.OPTIONS["Unlimited_Backlist_Pass"]["upfront_cost_eur"], "EUR", "fy2027_product_proposals_email.txt", FMT_EUR0),
    ]
    for i, (label, val, unit, src, fmt) in enumerate(inputs_rows, start=5):
        cached_v = None
        if label == "STANDARD_AT Monthly Price (ex-VAT)":
            cached_v = core.STD_MONTHLY_EX_VAT_EUR
        elif label == "PLUS_AT Monthly Price (ex-VAT)":
            cached_v = core.PLUS_MONTHLY_EX_VAT_EUR
        fl = FILL_ZEBRA if i % 2 == 0 else None
        put(ws5, 5, i, 1, label, font=F_BODY, fill=fl)
        put(ws5, 5, i, 2, val, fmt=fmt, font=F_BOLD if cached_v is None else F_BODY, fill=fl, align="right", cached=cached_v)
        put(ws5, 5, i, 3, unit, font=F_BODY, fill=fl, align="center")
        put(ws5, 5, i, 4, src, font=F_NOTE, fill=fl)

    put(ws5, 5, 34, 1, "Scope & Exclusions Note: Retained base revenue is evaluated on an incremental contribution-pool basis per Finance guidance "
        "(no double-charge of baseline 62% streaming pools). Studio narrator bookings, app-store reviews, and historical ad sponsorships are excluded.",
        font=F_NOTE, border=None)

    # TAB 2: Royalty Pool Settlement
    put(ws2, 2, 1, 1, "Bipartite User-Centric Royalty Settlement and Unlimited_Backlist_Pass Economics", font=F_TITLE, border=None)
    put(ws2, 2, 2, 1, "Post-April-2026 imprint ownership (28 imprints transferred to Major_Frontlist) | 18,420 active subscribers | Exact 65/35 expected settlement", font=F_SUB, border=None)

    put(ws2, 2, 4, 1, "1. Monthly Publisher Settlement: Baseline vs Unlimited_Backlist_Pass Expected Counterfactual (EUR)", font=F_SEC, border=None)
    hdrs2 = [
        "Publisher Group", "Base Monthly Hours", "Base UC Pool (EUR)", "Base Min Floor (EUR)",
        "Base Settled (EUR)", "Base Annualized (EUR)", "Pass Monthly Hours",
        "Pass UC Pool (EUR)", "Pass Min Floor (EUR)", "Pass Settled (EUR)", "Inc. Annual Royalty (EUR)"
    ]
    for col, h in enumerate(hdrs2, 1):
        put(ws2, 2, 5, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    fl_rates = [core.FLOOR_MAJOR_FRONTLIST_EUR_HR, core.FLOOR_MAJOR_BACKLIST_EUR_HR, 0.0, 0.0]
    fl_refs = ["'Commercial Inputs'!$B$13", "'Commercial Inputs'!$B$14", "0", "0"]
    for g_i, g_nm in enumerate(core.PUB_GROUPS):
        r = 6 + g_i
        h0 = float(s1d["hrs0_mo"][g_i])
        u0 = float(s1d["uc0_mo"][g_i]) if g_i < 3 else 0.0
        m0 = h0 * fl_rates[g_i]
        p0 = float(s1d["pay0_mo"][g_i])
        h1 = float(s1d["hrs1_mo"][g_i])
        u1 = float(s1d["uc1_mo"][g_i]) if g_i < 3 else 0.0
        m1 = h1 * fl_rates[g_i]
        p1 = float(s1d["pay1_mo"][g_i])

        put(ws2, 2, r, 1, g_nm, font=F_BOLD)
        put(ws2, 2, r, 2, h0, fmt=FMT_EUR0, align="right")
        put(ws2, 2, r, 3, u0, fmt=FMT_EUR0, align="right")
        put(ws2, 2, r, 4, f"=B{r}*{fl_refs[g_i]}" if g_i < 2 else 0.0, fmt=FMT_EUR0, align="right", cached=m0 if g_i < 2 else None)
        put(ws2, 2, r, 5, f"=MAX(C{r},D{r})" if g_i < 3 else 0.0, fmt=FMT_EUR0, font=F_BOLD, align="right", cached=p0 if g_i < 3 else None)
        put(ws2, 2, r, 6, f"=E{r}*12", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=p0 * 12.0)
        put(ws2, 2, r, 7, h1, fmt=FMT_EUR0, align="right")
        put(ws2, 2, r, 8, u1, fmt=FMT_EUR0, align="right")
        put(ws2, 2, r, 9, f"=G{r}*{fl_refs[g_i]}" if g_i < 2 else 0.0, fmt=FMT_EUR0, align="right", cached=m1 if g_i < 2 else None)
        put(ws2, 2, r, 10, f"=MAX(H{r},I{r})" if g_i < 3 else 0.0, fmt=FMT_EUR0, font=F_BOLD, align="right", cached=p1 if g_i < 3 else None)
        put(ws2, 2, r, 11, f"=(J{r}-E{r})*12", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=(p1 - p0) * 12.0)

    put(ws2, 2, 10, 1, "Total External Publishers", font=F_BOLD, fill=FILL_SUB, border=B_TOT)
    tot_specs2 = [
        (2, "=SUM(B6:B9)", float(np.sum(s1d["hrs0_mo"]))),
        (3, "=SUM(C6:C9)", float(np.sum(s1d["uc0_mo"][:3]))),
        (4, "=SUM(D6:D9)", float(s1d["hrs0_mo"][0]*fl_rates[0] + s1d["hrs0_mo"][1]*fl_rates[1])),
        (5, "=SUM(E6:E9)", float(np.sum(s1d["pay0_mo"]))),
        (6, "=SUM(F6:F9)", float(np.sum(s1d["pay0_mo"]) * 12.0)),
        (7, "=SUM(G6:G9)", float(np.sum(s1d["hrs1_mo"]))),
        (8, "=SUM(H6:H9)", float(np.sum(s1d["uc1_mo"][:3]))),
        (9, "=SUM(I6:I9)", float(s1d["hrs1_mo"][0]*fl_rates[0] + s1d["hrs1_mo"][1]*fl_rates[1])),
        (10, "=SUM(J6:J9)", float(np.sum(s1d["pay1_mo"]))),
        (11, "=SUM(K6:K9)", float(np.sum(s1d["pay1_mo"] - s1d["pay0_mo"]) * 12.0)),
    ]
    for col, form, cv in tot_specs2:
        put(ws2, 2, 10, col, form, fmt=FMT_EUR0, font=F_BOLD, fill=FILL_SUB, align="right", border=B_TOT, cached=cv)

    put(ws2, 2, 12, 1, "2. Unlimited_Backlist_Pass FY2027 P&L and Binding Margin Screen", font=F_SEC, border=None)
    for col, h in enumerate(["Line Item", "Amount / Value", "Unit", "Notes"], 1):
        put(ws2, 2, 13, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    addon_rev_yr = 12.0 * s1d["n_optin"] * core.OPTIONS["Unlimited_Backlist_Pass"]["addon_monthly_ex_vat_eur"]
    bl_gross_rev = g_s1["backlist_inc_rev_yr_eur"]
    bl_roy = g_s1["backlist_inc_royalty_yr_eur"]
    bl_mgn = g_s1["backlist_gross_margin_pct"] / 100.0
    bl_net = g_s1["backlist_net_contrib_eur"]

    s2_pnl = [
        ("Eligible Subscribers (>= 12.0 hr/mo)", s1d["n_elig"], "Subscribers", "From cleaned post-transfer listening logs", FMT_INT, None),
        ("Projected Opt-in Subscribers (65.0% uptake)", "=B14*0.65", "Subscribers", "65% projected take rate", FMT_EUR0, s1d["n_optin"]),
        ("Annual Add-on Revenue (ex-VAT)", "=B15*12*'Commercial Inputs'!B23", "EUR", "EUR 4.50/mo ex-10% Austrian VAT", FMT_EUR0, addon_rev_yr),
        ("Retained Base Subscription Revenue (ex-VAT)", "='Commercial Inputs'!B24", "EUR", "Pinned heavy-listener retention", FMT_EUR0, core.OPTIONS["Unlimited_Backlist_Pass"]["retained_base_rev_eur"]),
        ("Total Gross Incremental Revenue (ex-VAT)", "=B16+B17", "EUR", "Add-on + retained base", FMT_EUR0, bl_gross_rev),
        ("Incremental Publisher Royalty Cost", "=K10", "EUR", "User-Centric + Greater-Of (Major_Backlist EUR 0.36/hr floor binds)", FMT_EUR0, bl_roy),
        ("Incremental Gross Contribution Margin", "=(B18-B19)/B18", "Percent", "FAILS binding 42.0% board margin floor", FMT_PCT2, bl_mgn),
        ("Upfront Engineering & Licensing Cost", "='Commercial Inputs'!B32", "EUR", "Within EUR 240k cap", FMT_EUR0, core.OPTIONS["Unlimited_Backlist_Pass"]["upfront_cost_eur"]),
        ("FY2027 Net Incremental Contribution", "=B18-B19-B21", "EUR", "Disqualified by binding 42.0% gross margin floor", FMT_EUR0, bl_net),
    ]
    for idx, (lbl, val, unit, nt, fmt, cv) in enumerate(s2_pnl, start=14):
        is_mgn = (idx == 20)
        put(ws2, 2, idx, 1, lbl, font=F_BAD if is_mgn else F_BODY, fill=FILL_BAD if is_mgn else None)
        put(ws2, 2, idx, 2, val, fmt=fmt, font=F_BAD if is_mgn else F_BOLD, fill=FILL_BAD if is_mgn else None, align="right", cached=cv)
        put(ws2, 2, idx, 3, unit, font=F_BODY, fill=FILL_BAD if is_mgn else None, align="center")
        put(ws2, 2, idx, 4, nt, font=F_BAD if is_mgn else F_NOTE, fill=FILL_BAD if is_mgn else None)

    put(ws2, 2, 24, 1, "3. Post-Transfer Monthly Publisher Statement Reconciliation (Apr-Sep 2026 RMSE, EUR k/mo)", font=F_SEC, border=None)
    for col, h in enumerate(["Settlement Specification", "Post-Transfer RMSE (EUR k/mo)", "FY26 Annualized Major_Frontlist (EUR k)", "Backlist Pass Gross Margin"], 1):
        put(ws2, 2, 25, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")
    hdg_s1 = core.estimate_step1(world, "hedge")
    cal_s1 = core.estimate_step1(world, "calibrated")
    tie_rows = [
        ("Contractual User-Centric + Greater-Of (Post-Transfer)", g_s1["stmt_rmse_k"], g_s1["fy26_mf_royalty_yr_eur"]*1e-3, g_s1["backlist_gross_margin_pct"]/100.0, FILL_WIN),
        ("Platform-Aggregate Pro-Rata Pool", r_s1["stmt_rmse_k"], r_s1["fy26_mf_royalty_yr_eur"]*1e-3, r_s1["backlist_gross_margin_pct"]/100.0, None),
        ("Pro-Rata Pool + Contractual Minimums", info["of_s1"]["stmt_rmse_k"], info["of_s1"]["fy26_mf_royalty_yr_eur"]*1e-3, info["of_s1"]["backlist_gross_margin_pct"]/100.0, None),
        ("User-Centric Pool Without Per-Hour Minimums", hdg_s1["stmt_rmse_k"], hdg_s1["fy26_mf_royalty_yr_eur"]*1e-3, hdg_s1["backlist_gross_margin_pct"]/100.0, None),
        ("Pre-April-2026 Imprint Ownership (Pro-Rata)", cal_s1["stmt_rmse_k"], cal_s1["fy26_mf_royalty_yr_eur"]*1e-3, cal_s1["backlist_gross_margin_pct"]/100.0, None),
    ]
    for idx, (nm, rm, mf, mg, fl) in enumerate(tie_rows, start=26):
        put(ws2, 2, idx, 1, nm, font=F_WIN if fl else F_BODY, fill=fl)
        put(ws2, 2, idx, 2, rm, fmt=FMT_EUR2, font=F_WIN if fl else F_BODY, fill=fl, align="right")
        put(ws2, 2, idx, 3, mf, fmt=FMT_EURK, font=F_WIN if fl else F_BODY, fill=fl, align="right")
        put(ws2, 2, idx, 4, mg, fmt=FMT_PCT2, font=F_WIN if fl else F_BODY, fill=fl, align="right")

    # TAB 3: Home Shelf Attribution
    put(ws3, 3, 1, 1, "Cascading Home-Shelf Examination and Counterfactual Start Attribution", font=F_TITLE, border=None)
    put(ws3, 3, 2, 1, "Binomial MLE across 14 FY2026 layouts (4 promo-boosted) x 6 slots = 84 aggregated cells | Scroll continuation q = %.4f" % cas["q"], font=F_SUB, border=None)

    put(ws3, 3, 4, 1, "1. Estimated Home-Shelf Cascade Parameters vs Fixed-Position Model", font=F_SEC, border=None)
    for col, h in enumerate(["Publisher Group", "Cascade Appeal (a_g)", "Post-Start Stop Prob.", "Fixed-Position Appeal", "Cross-Layout Evidence"], 1):
        put(ws3, 3, 5, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")
    for g_i, g_nm in enumerate(core.PUB_GROUPS):
        r = 6 + g_i
        diag_s = (
            f"Slot-2 Original_Studio ratio (Frontlist vs Indie Slot 1) = {world['shelf']['cascade_slot2_ratio']:.3f}"
            if g_i == 0 else
            (f"Fixed-Position R^2 = {pbm['r2']:.4f} yet implies 1.000 Slot-2 invariance" if g_i == 1 else
             (f"Scroll continuation probability q = {cas['q']:.4f}" if g_i == 2 else "4 promo layouts identify full 9-param DBN identically"))
        )
        put(ws3, 3, r, 1, g_nm, font=F_BOLD)
        put(ws3, 3, r, 2, float(cas["a"][g_i]), fmt=FMT_DEC4, align="right")
        put(ws3, 3, r, 3, float(cas["s"][g_i]), fmt=FMT_DEC4, align="right")
        put(ws3, 3, r, 4, float(pbm["a"][g_i]), fmt=FMT_DEC4, align="right")
        put(ws3, 3, r, 5, diag_s, font=F_NOTE)

    put(ws3, 3, 11, 1, "2. Projected 6-Slot Shelf Starts per Session and Publisher Mix", font=F_SEC, border=None)
    for col, h in enumerate(["Shelf Lineup", "Major_Frontlist", "Major_Backlist", "Indie_Audio", "Original_Studio",
                             "Total Starts/Sess", "Inc. Lift vs Base", "Frontlist Share"], 1):
        put(ws3, 3, 12, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    sh_rows = [
        ("Baseline FY2026 Shelf", g_s2["base_starts_by_g"]),
        ("Commuter_Audio_Companion (Cascade)", g_s2["comp_starts_by_g"]),
        ("Frontlist_Spotlight_Shelf (Cascade)", g_s2["spot_starts_by_g"]),
        ("Frontlist_Spotlight_Shelf (Fixed-Position Model)", r_s2["spot_starts_by_g"]),
    ]
    for idx, (nm, vec) in enumerate(sh_rows, start=13):
        tot_v = float(np.sum(vec))
        base_tot = float(np.sum(g_s2["base_starts_by_g"]))
        lift_v = tot_v - base_tot if idx != 16 else float(np.sum(r_s2["spot_starts_by_g"]) - np.sum(r_s2["base_starts_by_g"]))
        mf_sh = float(vec[0] / tot_v)
        fl = FILL_WIN if idx == 14 else (FILL_ZEBRA if idx % 2 == 0 else None)
        put(ws3, 3, idx, 1, nm, font=F_WIN if idx == 14 else F_BODY, fill=fl)
        for j in range(4):
            put(ws3, 3, idx, 2 + j, float(vec[j]), fmt=FMT_DEC4, fill=fl, align="right")
        put(ws3, 3, idx, 6, f"=SUM(B{idx}:E{idx})", fmt=FMT_DEC4, font=F_BOLD, fill=fl, align="right", cached=tot_v)
        if idx == 13:
            put(ws3, 3, idx, 7, 0.0, fmt=FMT_PCT2, fill=fl, align="right")
        elif idx in (14, 15):
            put(ws3, 3, idx, 7, f"=F{idx}-$F$13", fmt=FMT_PCT2, font=F_BOLD, fill=fl, align="right", cached=lift_v)
        else:
            put(ws3, 3, idx, 7, lift_v, fmt=FMT_PCT2, font=F_BAD, fill=fl, align="right")
        put(ws3, 3, idx, 8, f"=B{idx}/F{idx}", fmt=FMT_PCT2, font=F_BOLD if idx == 15 else F_BODY, fill=fl, align="right", cached=mf_sh)

    put(ws3, 3, 18, 1, "3. FY2027 Home-Shelf Revenue and Incremental Royalty (900,000 Sessions)", font=F_SEC, border=None)
    for col, h in enumerate(["Candidate Shelf Component", "Inc. Starts", "Shelf Gross Rev (EUR)", "Pos. Delta Frontlist",
                             "Pos. Delta Non-Frontlist", "Shelf Inc. Royalty (EUR)"], 1):
        put(ws3, 3, 19, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    opt_comp = bundle["options_table"][0]
    opt_spot = bundle["options_table"][3]
    put(ws3, 3, 20, 1, "Commuter_Audio_Companion (Home-Shelf Leg)", font=F_BOLD)
    put(ws3, 3, 20, 2, "='Commercial Inputs'!B18*G14", fmt=FMT_INT, align="right", cached=opt_comp["inc_starts"])
    put(ws3, 3, 20, 3, "=B20*'Commercial Inputs'!B19", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=opt_comp["shelf_rev_eur"])
    put(ws3, 3, 20, 4, "=MAX(0,(B14-B13)*'Commercial Inputs'!B18)", fmt=FMT_INT, align="right", cached=max(0.0, opt_comp["delta_mf_starts"]))
    put(ws3, 3, 20, 5, "=MAX(0,(SUM(C14:E14)-SUM(C13:E13))*'Commercial Inputs'!B18)", fmt=FMT_INT, align="right", cached=max(0.0, opt_comp["delta_oth_starts"]))
    put(ws3, 3, 20, 6, "=D20*'Commercial Inputs'!B20+E20*'Commercial Inputs'!B21", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=opt_comp["shelf_roy_eur"])

    put(ws3, 3, 21, 1, "Frontlist_Spotlight_Shelf (Full Candidate)", font=F_BOLD)
    put(ws3, 3, 21, 2, "='Commercial Inputs'!B18*G15", fmt=FMT_INT, align="right", cached=opt_spot["inc_starts"])
    put(ws3, 3, 21, 3, "=B21*'Commercial Inputs'!B19", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=opt_spot["gross_rev_eur"])
    put(ws3, 3, 21, 4, "=MAX(0,(B15-B13)*'Commercial Inputs'!B18)", fmt=FMT_INT, align="right", cached=max(0.0, opt_spot["delta_mf_starts"]))
    put(ws3, 3, 21, 5, "=MAX(0,(SUM(C15:E15)-SUM(C13:E13))*'Commercial Inputs'!B18)", fmt=FMT_INT, align="right", cached=max(0.0, opt_spot["delta_oth_starts"]))
    put(ws3, 3, 21, 6, "=D21*'Commercial Inputs'!B20+E21*'Commercial Inputs'!B21", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=opt_spot["inc_royalty_eur"])

    # TAB 4: Credit Wallet Rollover (domain-native labels — zero F3a/Golden tags!)
    put(ws4, 4, 1, 1, "Stateful FIFO Credit-Wallet Rollover Analysis (3-Month vs 9-Month Cap)", font=F_TITLE, border=None)
    put(ws4, 4, 2, 1, "14,857 active STANDARD_AT subscribers x 24 closed months (2024-10..2026-09) | Periodic steady state (Delta Balance = 0.000)", font=F_SUB, border=None)

    for col, h in enumerate(["Wallet Metric", "Empirical Bursty FIFO", "Redeemed-Only Ledger", "Stationary Poisson Queue", "Operational Reconciliation"], 1):
        put(ws4, 4, 4, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    ann_grants = world["wallet"]["ann_grants"]
    e3_g = g_s3["exp_rate_cap3_est_pct"] / 100.0
    e9_g = g_s3["exp_rate_cap9_pct"] / 100.0
    e3_d = d_s3["exp_rate_cap3_est_pct"] / 100.0
    e9_d = d_s3["exp_rate_cap9_pct"] / 100.0
    e3_r = r_s3["exp_rate_cap3_pred_pct"] / 100.0
    e9_r = r_s3["exp_rate_cap9_pct"] / 100.0

    put(ws4, 4, 5, 1, "Annual STANDARD_AT Credit Grants", font=F_BODY)
    for col in (2, 3, 4):
        put(ws4, 4, 5, col, "='Commercial Inputs'!$B$17*12", fmt=FMT_INT, align="right", cached=ann_grants)
    put(ws4, 4, 5, 5, "14,857 active Standard accounts x 12 monthly grants", font=F_NOTE)

    put(ws4, 4, 6, 1, "Periodic Steady-State Cap=3 Expiry Rate", font=F_BOLD)
    put(ws4, 4, 6, 2, e3_g, fmt=FMT_PCT2, font=F_WIN, fill=FILL_WIN, align="right")
    put(ws4, 4, 6, 3, e3_d, fmt=FMT_PCT2, align="right")
    put(ws4, 4, 6, 4, e3_r, fmt=FMT_PCT2, font=F_BAD, fill=FILL_BAD, align="right")
    put(ws4, 4, 6, 5, f"Actual ledger cap=3 expiry is {world['wallet']['obs_cap3_exp_pct']:.2f}% (Poisson predicts {r_s3['exp_rate_cap3_pred_pct']:.2f}%; median Fano = {world['wallet']['fano_median']:.2f})", font=F_NOTE)

    put(ws4, 4, 7, 1, "Periodic Steady-State Cap=3 Redemption Rate (1 - Expiry)", font=F_BODY)
    put(ws4, 4, 7, 2, "=1-B6", fmt=FMT_PCT2, font=F_BOLD, align="right", cached=1.0 - e3_g)
    put(ws4, 4, 7, 3, "=1-C6", fmt=FMT_PCT2, align="right", cached=1.0 - e3_d)
    put(ws4, 4, 7, 4, "=1-D6", fmt=FMT_PCT2, align="right", cached=1.0 - e3_r)
    put(ws4, 4, 7, 5, "Applied to Commuter_Audio_Companion retained Standard sub-months", font=F_NOTE)

    put(ws4, 4, 8, 1, "Periodic Steady-State Cap=9 Expiry Rate", font=F_BOLD)
    put(ws4, 4, 8, 2, e9_g, fmt=FMT_PCT2, font=F_WIN, fill=FILL_WIN, align="right")
    put(ws4, 4, 8, 3, e9_d, fmt=FMT_PCT2, align="right")
    put(ws4, 4, 8, 4, e9_r, fmt=FMT_PCT2, align="right")
    put(ws4, 4, 8, 5, "Periodic steady-state FIFO replay (72-month burn-in, Delta Balance = 0)", font=F_NOTE)

    put(ws4, 4, 9, 1, "Annualized Unlocked Paid Credits (Cap 3 -> 9)", font=F_BOLD)
    put(ws4, 4, 9, 2, "=B5*(B6-B8)", fmt=FMT_INT, font=F_WIN, fill=FILL_WIN, align="right", cached=g_s3["unlocked_credits_yr"])
    put(ws4, 4, 9, 3, "=C5*(C6-C8)", fmt=FMT_INT, align="right", cached=d_s3["unlocked_credits_yr"])
    put(ws4, 4, 9, 4, "=D5*(D6-D8)", fmt=FMT_INT, align="right", cached=r_s3["unlocked_credits_yr"])
    put(ws4, 4, 9, 5, "Additional annual credits redeemed instead of expiring", font=F_NOTE)

    put(ws4, 4, 10, 1, "Rollover_Credit_Plus Incremental Royalty Cost (EUR)", font=F_BOLD)
    put(ws4, 4, 10, 2, "=B9*'Commercial Inputs'!$B$15", fmt=FMT_EUR0, font=F_WIN, fill=FILL_WIN, align="right", cached=g_s3["rollover_inc_royalty_eur"])
    put(ws4, 4, 10, 3, "=C9*'Commercial Inputs'!$B$15", fmt=FMT_EUR0, align="right", cached=d_s3["rollover_inc_royalty_eur"])
    put(ws4, 4, 10, 4, "=D9*'Commercial Inputs'!$B$15", fmt=FMT_EUR0, align="right", cached=r_s3["rollover_inc_royalty_eur"])
    put(ws4, 4, 10, 5, "Settled at EUR 6.45 per redeemed credit per licensing agreement", font=F_NOTE)

    put(ws4, 4, 12, 1, "Commuter_Audio_Companion Retained Standard Leg (Cap=3)", font=F_SEC, border=None)
    put(ws4, 4, 13, 1, "Retained Standard Revenue (37,800 sub-months ex-VAT)", font=F_BODY)
    put(ws4, 4, 13, 2, "='Commercial Inputs'!B22*'Commercial Inputs'!B9", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=opt_comp["ret_rev_eur"])
    put(ws4, 4, 14, 1, "Retained Standard Credit Royalty (Cap=3 Redemption Rate x EUR 6.45)", font=F_BODY)
    put(ws4, 4, 14, 2, "='Commercial Inputs'!B22*B7*'Commercial Inputs'!B15", fmt=FMT_EUR0, font=F_BOLD, align="right", cached=opt_comp["ret_roy_eur"])

    # TAB 1: Roadmap Decision
    opts = bundle["options_table"]
    put(ws1, 1, 1, 1, "Klangwerk Audio GmbH - FY2027 Product Roadmap Option Selection", font=F_TITLE, border=None)
    put(ws1, 1, 2, 1,
        f"RECOMMENDATION: Fund Commuter_Audio_Companion (+EUR {opts[0]['net_contrib_eur']*1e-3:.1f}k FY2027 net incremental contribution, "
        f"{opts[0]['gross_margin_pct']:.1f}% gross margin, EUR 165.0k upfront), rejecting Podcast_AdFree_Club (+EUR {opts[1]['net_contrib_eur']*1e-3:.1f}k), "
        f"Rollover_Credit_Plus (+EUR {opts[2]['net_contrib_eur']*1e-3:.1f}k), Frontlist_Spotlight_Shelf (+EUR {opts[3]['net_contrib_eur']*1e-3:.1f}k), "
        f"and margin-disqualified Unlimited_Backlist_Pass ({opts[4]['gross_margin_pct']:.1f}% gross margin < 42.0% binding floor).",
        font=F_WIN, fill=FILL_WIN, border=B_CELL)
    ws1.merge_cells("A2:I2")
    ws1.row_dimensions[2].height = 34

    put(ws1, 1, 4, 1, "1. FY2027 Candidate Option Comparison and Binding Governance Screens (EUR)", font=F_SEC, border=None)
    hdrs1 = [
        "Product Roadmap Option", "Gross Inc. Rev (EUR)", "Inc. Royalty / Creator (EUR)",
        "Gross Contrib. (EUR)", "Gross Margin", "Upfront Cost (EUR)",
        "Net Inc. Contrib. (EUR)", "Eligibility Screen", "Action"
    ]
    for col, h in enumerate(hdrs1, 1):
        put(ws1, 1, 5, col, h, font=F_HDR, fill=FILL_HDR, align="center" if col > 1 else "left")

    opt_formulas = [
        ("Commuter_Audio_Companion", "='Home Shelf Attribution'!C20+'Credit Wallet Rollover'!B13",
         "='Home Shelf Attribution'!F20+'Credit Wallet Rollover'!B14", "='Commercial Inputs'!B28", opts[0]),
        ("Podcast_AdFree_Club", "='Commercial Inputs'!B26",
         "='Commercial Inputs'!B26*'Commercial Inputs'!B27", "='Commercial Inputs'!B29", opts[1]),
        ("Rollover_Credit_Plus", "='Commercial Inputs'!B25",
         "='Credit Wallet Rollover'!B10", "='Commercial Inputs'!B30", opts[2]),
        ("Frontlist_Spotlight_Shelf", "='Home Shelf Attribution'!C21",
         "='Home Shelf Attribution'!F21", "='Commercial Inputs'!B31", opts[3]),
        ("Unlimited_Backlist_Pass", "='Royalty Pool Settlement'!B18",
         "='Royalty Pool Settlement'!B19", "='Commercial Inputs'!B32", opts[4]),
    ]
    for idx, (nm, f_rev, f_roy, f_up, row_d) in enumerate(opt_formulas, start=6):
        is_win = (nm == "Commuter_Audio_Companion")
        is_bad = (nm == "Unlimited_Backlist_Pass")
        fl = FILL_WIN if is_win else (FILL_BAD if is_bad else (FILL_ZEBRA if idx % 2 == 0 else None))
        fn = F_WIN if is_win else (F_BAD if is_bad else F_BODY)
        elig_str = "ELIGIBLE" if row_d["meets_margin"] else "INELIGIBLE (<42%)"
        act_str = "FUND" if is_win else ("DISQUALIFIED" if is_bad else "DO NOT FUND")

        put(ws1, 1, idx, 1, nm, font=F_WIN if is_win else (F_BAD if is_bad else F_BOLD), fill=fl)
        put(ws1, 1, idx, 2, f_rev, fmt=FMT_EUR0, font=fn, fill=fl, align="right", cached=row_d["gross_rev_eur"])
        put(ws1, 1, idx, 3, f_roy, fmt=FMT_EUR0, font=fn, fill=fl, align="right", cached=row_d["inc_royalty_eur"])
        put(ws1, 1, idx, 4, f"=B{idx}-C{idx}", fmt=FMT_EUR0, font=fn, fill=fl, align="right",
            cached=row_d["gross_rev_eur"] - row_d["inc_royalty_eur"])
        put(ws1, 1, idx, 5, f"=D{idx}/B{idx}", fmt=FMT_PCT1, font=F_BAD if is_bad else fn, fill=fl, align="right",
            cached=row_d["gross_margin_pct"] / 100.0)
        put(ws1, 1, idx, 6, f_up, fmt=FMT_EUR0, font=fn, fill=fl, align="right", cached=row_d["upfront_eur"])
        put(ws1, 1, idx, 7, f"=D{idx}-F{idx}", fmt=FMT_EUR0, font=F_WIN if is_win else (F_BAD if is_bad else F_BOLD),
            fill=fl, align="right", cached=row_d["net_contrib_eur"])
        put(ws1, 1, idx, 8, f'=IF(AND(F{idx}<=\'Commercial Inputs\'!$B$5,E{idx}>=\'Commercial Inputs\'!$B$6),"ELIGIBLE","INELIGIBLE (<42%)")',
            font=fn, fill=fl, align="center", cached=elig_str)
        put(ws1, 1, idx, 9, f'=IF(AND(H{idx}="ELIGIBLE",G{idx}=MAX($G$6:$G$9)),"FUND",IF(H{idx}<>"ELIGIBLE","DISQUALIFIED","DO NOT FUND"))',
            font=F_WIN if is_win else (F_BAD if is_bad else F_BODY), fill=fl, align="center", cached=act_str)

    put(ws1, 1, 11, 1, "Winning Lead vs Highest Eligible Runner-Up (Podcast_AdFree_Club)", font=F_BOLD, fill=FILL_SUB, border=B_TOT)
    put(ws1, 1, 11, 7, "=G6-G7", fmt=FMT_EUR0, font=F_WIN, fill=FILL_SUB, align="right", border=B_TOT,
        cached=opts[0]["net_contrib_eur"] - opts[1]["net_contrib_eur"])

    # Section 2: Commercial Assumption Sensitivities (authentic finance review table!)
    put(ws1, 1, 13, 1, "2. Commercial Modeling Sensitivities (Net Incremental Contribution, EUR k)", font=F_SEC, border=None)
    for col, h in enumerate(["Modeling Assumption Case", "Commuter", "Podcast", "Rollover", "Spotlight", "Backlist Pass", "Implied Selection", "Historical Verification Check"], 1):
        put(ws1, 1, 14, col, h, font=F_HDR, fill=FILL_HDR, align="center" if 1 < col < 7 else "left")

    lat = bundle["spec"]["lattice"]
    sc_rows = [
        ("Base Case (Contractual UC + Cascade + Bursty FIFO)",
         opts[0]["net_contrib_eur"]*1e-3, opts[1]["net_contrib_eur"]*1e-3,
         opts[2]["net_contrib_eur"]*1e-3, opts[3]["net_contrib_eur"]*1e-3,
         opts[4]["net_contrib_eur"]*1e-3, "Commuter_Audio_Companion",
         f"Matches Apr-Sep statements (EUR {g_s1['stmt_rmse_k']:.2f}k RMSE), Slot-2 ({world['shelf']['cascade_slot2_ratio']:.3f}), cap=3 ({world['wallet']['obs_cap3_exp_pct']:.2f}%)", FILL_WIN),
        ("If Platform-Aggregate Pro-Rata Pool Assumed",
         lat["S1"]["Commuter_Audio_Companion"], lat["S1"]["Podcast_AdFree_Club"],
         lat["S1"]["Rollover_Credit_Plus"], lat["S1"]["Frontlist_Spotlight_Shelf"],
         lat["S1"]["Unlimited_Backlist_Pass"], "Unlimited_Backlist_Pass",
         f"Fails Apr-Sep statements by EUR {r_s1['stmt_rmse_k']:.2f}k/mo RMSE", None),
        ("If Fixed-Position Shelf Assumed (No Click-Stopping)",
         lat["S2"]["Commuter_Audio_Companion"], lat["S2"]["Podcast_AdFree_Club"],
         lat["S2"]["Rollover_Credit_Plus"], lat["S2"]["Frontlist_Spotlight_Shelf"],
         lat["S2"]["Unlimited_Backlist_Pass"], "Frontlist_Spotlight_Shelf",
         f"Implies Slot-2 ratio 1.000 vs observed {world['shelf']['cascade_slot2_ratio']:.3f}", None),
        ("If Stationary Poisson Wallet Assumed",
         lat["S3"]["Commuter_Audio_Companion"], lat["S3"]["Podcast_AdFree_Club"],
         lat["S3"]["Rollover_Credit_Plus"], lat["S3"]["Frontlist_Spotlight_Shelf"],
         lat["S3"]["Unlimited_Backlist_Pass"], "Rollover_Credit_Plus",
         f"Predicts {r_s3['exp_rate_cap3_pred_pct']:.2f}% cap=3 expiry vs {world['wallet']['obs_cap3_exp_pct']:.2f}% actual", None),
    ]
    for idx, (nm, c1, c2, c3, c4, c5, wn, why, fl) in enumerate(sc_rows, start=15):
        put(ws1, 1, idx, 1, nm, font=F_WIN if fl == FILL_WIN else F_BODY, fill=fl)
        for j, v in enumerate((c1, c2, c3, c4, c5), start=2):
            put(ws1, 1, idx, j, v, fmt=FMT_EURK, font=F_BOLD if fl == FILL_WIN else F_BODY, fill=fl, align="right")
        put(ws1, 1, idx, 7, wn, font=F_WIN if fl == FILL_WIN else F_BAD, fill=fl)
        put(ws1, 1, idx, 8, why, font=F_NOTE, fill=fl)

    widths_map = {
        ws1: [38, 18, 22, 18, 13, 17, 20, 19, 36],
        ws2: [28, 16, 17, 17, 17, 19, 16, 17, 17, 17, 20],
        ws3: [38, 16, 18, 18, 18, 18, 17, 16],
        ws4: [44, 18, 20, 22, 50],
        ws5: [42, 18, 14, 44],
    }
    for ws, ws_w in widths_map.items():
        ws.views.sheetView[0].showGridLines = True
        ws.freeze_panes = "A6" if ws in (ws1, ws2, ws3) else "A5"
        for col_i, w_val in enumerate(ws_w, start=1):
            ws.column_dimensions[get_column_letter(col_i)].width = w_val
        ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0

    wb.save(path)
    _inject_cached_values(path, cache)
    postprocess.normalize_ooxml(
        path,
        creator=AUTHOR,
        last_by=REVIEWER,
        created="2026-10-05T14:10:00Z",
        modified="2026-10-06T15:42:00Z",
        title="Klangwerk Audio FY2027 Product Roadmap Option Sizing",
        excel=True,
        company=ORG,
    )


def _write_html_deliverable(path, bundle):
    opts = bundle["options_table"]
    info = bundle["info"]
    g_s1, g_s2, g_s3 = info["g_s1"], info["g_s2"], info["g_s3"]
    r_s1, r_s2, r_s3 = info["r_s1"], info["r_s2"], info["r_s3"]
    d_s3 = info["d_s3"]
    world = bundle["world"]

    max_val = 400.0
    bar_svg_rows = []
    for i, row in enumerate(opts):
        y = 18 + i * 44
        val_k = row["net_contrib_eur"] * 1e-3
        bw = max(6.0, (val_k / max_val) * 340.0)
        is_win = (row["option"] == "Commuter_Audio_Companion")
        is_bad = (not row["meets_margin"])
        fill = "#0F6E6E" if is_win else ("#C0392B" if is_bad else "#64748B")
        tag = "FUND" if is_win else ("INELIGIBLE (&lt;42% margin)" if is_bad else f"{row['gross_margin_pct']:.1f}% margin")
        bar_svg_rows.append(
            f'<text x="200" y="{y + 18}" text-anchor="end" font-size="12" font-weight="{"700" if is_win else "500"}" fill="#1E293B">{html_lib.escape(row["option"])}</text>'
            f'<rect x="212" y="{y + 4}" width="{bw:.1f}" height="22" rx="3" fill="{fill}" opacity="{"1.0" if is_win else "0.86"}"/>'
            f'<text x="{212 + bw + 8:.1f}" y="{y + 19}" font-size="12" font-weight="{"700" if is_win else "500"}" fill="{fill}">+EUR {val_k:.1f}k ({tag})</text>'
        )
    svg_chart = (
        '<svg viewBox="0 0 740 250" width="100%" role="img" aria-label="FY2027 Net Incremental Contribution by Product Option">'
        '<rect width="740" height="250" fill="#FAFCFD" rx="6" stroke="#DCE4EA"/>'
        '<line x1="212" y1="12" x2="212" y2="238" stroke="#94A3B8" stroke-width="1"/>'
        + "".join(bar_svg_rows) +
        '</svg>'
    )

    opt_table_rows = []
    for row in opts:
        cls = ' class="winner"' if row["option"] == "Commuter_Audio_Companion" else (' class="disq"' if not row["meets_margin"] else "")
        opt_table_rows.append(
            f"<tr{cls}>"
            f"<td>{html_lib.escape(row['option'])}</td>"
            f"<td class='num'>EUR {row['gross_rev_eur']*1e-3:,.1f}k</td>"
            f"<td class='num'>EUR {row['inc_royalty_eur']*1e-3:,.1f}k</td>"
            f"<td class='num'>{row['gross_margin_pct']:.1f}%</td>"
            f"<td class='num'>EUR {row['upfront_eur']*1e-3:,.0f}k</td>"
            f"<td class='num'><strong>+EUR {row['net_contrib_eur']*1e-3:,.1f}k</strong></td>"
            f"<td>{html_lib.escape(row['decision'])}</td>"
            f"</tr>"
        )

    lead_k = (opts[0]["net_contrib_eur"] - opts[1]["net_contrib_eur"]) * 1e-3
    drop_pct = (1.0 - world["shelf"]["cascade_slot2_ratio"]) * 100.0
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Klangwerk Audio GmbH &mdash; FY2027 Product Roadmap Decision Brief</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #1E293B; background: #F4F7F9; margin: 0; padding: 28px 18px; line-height: 1.55; }}
  .wrap {{ max-width: 880px; margin: 0 auto; background: #FFFFFF; border: 1px solid #D8E1E8; border-radius: 8px; padding: 34px 40px; }}
  .meta {{ font-size: 12px; color: #52606D; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 6px; }}
  h1 {{ font-size: 23px; margin: 0 0 18px 0; color: #0F2A38; }}
  h2 {{ font-size: 16px; margin: 26px 0 10px 0; color: #0F4C5C; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; }}
  .call {{ background: #E6F4F1; border-left: 5px solid #0F6E6E; padding: 15px 18px; border-radius: 4px; margin-bottom: 22px; }}
  .call strong {{ color: #0B4F4F; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0 18px 0; font-size: 13.5px; }}
  th {{ background: #1B3A4B; color: #FFFFFF; text-align: left; padding: 9px 10px; font-weight: 600; }}
  td {{ padding: 8px 10px; border-bottom: 1px solid #E2E8F0; }}
  th.num, td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tr.winner td {{ background: #EBF7F4; font-weight: 600; }}
  tr.disq td {{ background: #FDF2F2; color: #8B2323; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 16px 0; }}
  .card {{ background: #F8FAFC; border: 1px solid #DCE4EA; border-radius: 6px; padding: 13px 15px; }}
  .card .k {{ font-size: 11.5px; color: #52606D; text-transform: uppercase; letter-spacing: 0.04em; }}
  .card .v {{ font-size: 20px; font-weight: 700; color: #0F2A38; margin: 4px 0; }}
  .card .d {{ font-size: 12.5px; color: #475569; }}
  .foot {{ font-size: 12px; color: #64748B; margin-top: 24px; border-top: 1px solid #E2E8F0; padding-top: 12px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="meta">Klangwerk Audio GmbH &middot; Vienna &amp; Graz &middot; FY2027 Roadmap Review &middot; As of 30 September 2026</div>
  <h1>Fund Commuter_Audio_Companion for FY2027 (+EUR {opts[0]["net_contrib_eur"]*1e-3:.1f}k Net Contribution)</h1>

  <div class="call">
    <strong>Recommendation:</strong> Fund <strong>Commuter_Audio_Companion</strong> for FY2027 and reject Podcast_AdFree_Club, Rollover_Credit_Plus, Frontlist_Spotlight_Shelf, and Unlimited_Backlist_Pass. Within the EUR 240k upfront cash cap and binding 42.0% gross contribution margin floor, Commuter_Audio_Companion delivers +EUR {opts[0]["net_contrib_eur"]*1e-3:.1f}k in 12-month net incremental contribution at a {opts[0]["gross_margin_pct"]:.1f}% gross margin (EUR 165k upfront), clearing runner-up Podcast_AdFree_Club (+EUR {opts[1]["net_contrib_eur"]*1e-3:.1f}k) by +EUR {lead_k:.1f}k.
  </div>

  <div class="grid">
    <div class="card">
      <div class="k">Backlist Pass Gross Margin</div>
      <div class="v">{g_s1["backlist_gross_margin_pct"]:.2f}%</div>
      <div class="d">EUR {g_s1["backlist_inc_royalty_yr_eur"]*1e-3:.1f}k incremental royalty breaks the 42.0% floor (pro-rata reads {r_s1["backlist_gross_margin_pct"]:.2f}%).</div>
    </div>
    <div class="card">
      <div class="k">Spotlight vs Companion Lift</div>
      <div class="v">+{g_s2["spot_inc_starts_pp"]:.2f} pp / +{g_s2["comp_inc_starts_pp"]:.2f} pp</div>
      <div class="d">Top-slot click-stopping cuts Spotlight lift from +{r_s2["spot_inc_starts_pp"]:.2f} pp (fixed-position) to +{g_s2["spot_inc_starts_pp"]:.2f} pp at {g_s2["spot_frontlist_share_pct"]:.2f}% Frontlist share.</div>
    </div>
    <div class="card">
      <div class="k">Rollover 9m Royalty Cost</div>
      <div class="v">EUR {g_s3["rollover_inc_royalty_eur"]*1e-3:.1f}k</div>
      <div class="d">{g_s3["unlocked_credits_yr"]*1e-3:.2f}k unlocked credits/yr ({g_s3["exp_rate_cap9_pct"]:.2f}% cap=9 expiry) vs EUR {r_s3["rollover_inc_royalty_eur"]*1e-3:.1f}k under Poisson.</div>
    </div>
  </div>

  <h2>FY2027 Candidate Sizing and Governance Screening</h2>
  {svg_chart}
  <table>
    <thead>
      <tr>
        <th>Candidate Option</th>
        <th class="num">Gross Inc. Rev</th>
        <th class="num">Inc. Royalties</th>
        <th class="num">Gross Margin</th>
        <th class="num">Upfront</th>
        <th class="num">Net Contrib.</th>
        <th>Screen / Call</th>
      </tr>
    </thead>
    <tbody>
      {"".join(opt_table_rows)}
    </tbody>
  </table>

  <h2>1. Publisher Royalty Pool Ratchet Disqualifies Unlimited_Backlist_Pass</h2>
  <p>After stripping offline mobile retry duplicates, removing &lt;30-second previews, netting 10.0% Austrian reduced audiobook VAT (&sect;10 Abs. 2 UStG), and applying the 1 April 2026 transfer of 28 acquired imprints into Major_Frontlist, subscriber-level User-Centric settlement with publisher-level Greater-Of per-hour minimums (EUR 0.52/hr Major_Frontlist, EUR 0.36/hr Major_Backlist) reconciles the six closed post-transfer remittance statements to EUR {g_s1["stmt_rmse_k"]:.2f}k/month RMSE (compared with EUR {r_s1["stmt_rmse_k"]:.2f}k/month under platform-aggregate pro-rata pooling). Post-transfer annualized Major_Frontlist payout stands at EUR {g_s1["fy26_mf_royalty_yr_eur"]*1e-3:.1f}k.</p>
  <p>Under Unlimited_Backlist_Pass (exact expected-value settlement across 65.0% opt-in and 35.0% non-opt-in among subscribers averaging &gt;=12.0 hr/month), heavy listeners triple Major_Backlist and Indie_Audio listening hours, driving Major_Backlist onto its binding EUR 0.36/hr minimum while light commuters stay concentrated on Major_Frontlist. Incremental publisher royalties reach EUR {g_s1["backlist_inc_royalty_yr_eur"]*1e-3:.1f}k against EUR {g_s1["backlist_inc_rev_yr_eur"]*1e-3:.1f}k ex-VAT incremental revenue, compressing gross contribution margin to {g_s1["backlist_gross_margin_pct"]:.2f}% and disqualifying the option below the 42.0% floor.</p>

  <h2>2. Top-Slot Click-Stopping Cuts Frontlist_Spotlight_Shelf Below Commuter_Audio_Companion</h2>
  <p>Across the 14 historical FY2026 6-slot editorial layouts (four carrying historical promo boosts, 58,195 sessions aggregated to 84 cells), a fixed-position model fits historical marginals tightly (R&sup2; = {bundle["pbm"]["r2"]:.4f}) yet predicts that Slot-2 conversion is invariant to Slot 1. In actual weekly telemetry, Slot-2 Original_Studio start conversion falls {drop_pct:.1f}% when Slot 1 holds Major_Frontlist rather than Indie_Audio (ratio {world["shelf"]["cascade_slot2_ratio"]:.3f} vs 1.000), confirming top-to-bottom browsing and stopping upon launching the full-screen player.</p>
  <p>Under the fitted cascading examination model (scroll continuation q = {bundle["cascade"]["q"]:.3f}), stacking three Major_Frontlist slots in Frontlist_Spotlight_Shelf cannibalizes lower slots, holding net lift to +{g_s2["spot_inc_starts_pp"]:.2f} pp (with {g_s2["spot_frontlist_share_pct"]:.2f}% of starts incurring EUR 0.90 Frontlist royalty, netting +EUR {opts[3]["net_contrib_eur"]*1e-3:.1f}k) rather than the fixed-position projection of +{r_s2["spot_inc_starts_pp"]:.2f} pp. Commuter_Audio_Companion adds +{g_s2["comp_inc_starts_pp"]:.2f} pp tilted toward owned Original_Studio titles alongside 37,800 retained Standard subscriber-months, netting +EUR {opts[0]["net_contrib_eur"]*1e-3:.1f}k.</p>

  <h2>3. Bursty Credit Demand Makes Rollover_Credit_Plus Much Costlier Than Standard Models Predict</h2>
  <p>Standard-plan subscribers (14,857 accounts, 178,284 annual credit grants) exhibit clustered burst-and-drought consumption: combining credit_wallet_monthly_2024_2026.csv with DENIED_ZERO_BALANCE requests in catalog_entitlement_log_2024_2026.csv yields a median user variance-to-mean ratio of {world["wallet"]["fano_median"]:.2f} and an observed 3-month cap expiry rate of {world["wallet"]["obs_cap3_exp_pct"]:.2f}%. Stationary per-user Poisson FIFO modeling predicts only {r_s3["exp_rate_cap3_pred_pct"]:.2f}% expiry at cap=3, while replaying redeemed credits alone omits zero-balance binge demand.</p>
  <p>Evaluating the reconstructed 24-month demand traces at periodic steady state (72-month burn-in, zero balance drift) drops expiry from {g_s3["exp_rate_cap3_est_pct"]:.2f}% at cap=3 to {g_s3["exp_rate_cap9_pct"]:.2f}% at cap=9, unlocking {g_s3["unlocked_credits_yr"]*1e-3:.2f}k additional paid redemptions per year at EUR 6.45 each (EUR {g_s3["rollover_inc_royalty_eur"]*1e-3:.1f}k incremental royalty vs EUR {r_s3["rollover_inc_royalty_eur"]*1e-3:.1f}k under Poisson or EUR {d_s3["rollover_inc_royalty_eur"]*1e-3:.1f}k on redeemed-only logs). That puts Rollover_Credit_Plus at +EUR {opts[2]["net_contrib_eur"]*1e-3:.1f}k, behind Commuter_Audio_Companion and Podcast_AdFree_Club.</p>

  <div class="foot">
    <strong>Conventions &amp; Exclusions:</strong> All currency figures are EUR ex-10.0% Austrian reduced audiobook VAT (&sect;10 Abs. 2 UStG), evaluated as of 30 September 2026 for FY2027 (2026-10-01 to 2027-09-30) on an incremental contribution-pool basis per Finance guidance (baseline 62% streaming pools are already funded in base budgets). Studio narrator bookings, app-store reviews, and historical ad-supported podcast sponsorships are excluded.
  </div>
</div>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_doc)


def build_goldens(out_root, world=None):
    golden_dir = os.path.join(out_root, "golden")
    os.makedirs(golden_dir, exist_ok=True)
    for fn in os.listdir(golden_dir):
        fp = os.path.join(golden_dir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    bundle = _compute_golden_bundle(world)
    csv_path = os.path.join(golden_dir, "klangwerk_fy2027_unit_economics.csv")
    xlsx_path = os.path.join(golden_dir, "klangwerk_fy2027_option_sizing.xlsx")
    html_path = os.path.join(golden_dir, "klangwerk_fy2027_roadmap_brief.html")

    _write_csv_deliverable(csv_path, bundle)
    _write_xlsx_deliverable(xlsx_path, bundle)
    _write_html_deliverable(html_path, bundle)

    stamps = {
        "klangwerk_fy2027_unit_economics.csv": dt.datetime(2026, 10, 5, 11, 24, 18, tzinfo=dt.timezone.utc),
        "klangwerk_fy2027_option_sizing.xlsx": dt.datetime(2026, 10, 6, 15, 42, 0, tzinfo=dt.timezone.utc),
        "klangwerk_fy2027_roadmap_brief.html": dt.datetime(2026, 10, 7, 9, 38, 44, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(golden_dir, stamps)
    zip_path = os.path.join(out_root, "golden.zip")
    postprocess.zip_folder(golden_dir, zip_path, zone="Europe/Vienna")

    return {
        "golden_dir": golden_dir,
        "zip_path": zip_path,
        "files": sorted(stamps.keys()),
        "bundle": bundle,
    }


if __name__ == "__main__":
    out_dir = os.path.abspath(os.path.join(HERE, ".."))
    res = build_goldens(out_dir)
    print("Built %d golden deliverables -> %s" % (len(res["files"]), res["zip_path"]))
    for fn in res["files"]:
        print(" ", fn)
