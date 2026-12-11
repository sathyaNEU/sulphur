#!/usr/bin/env python3
"""task34/generator/pack.py: Deterministic banking-process data generator for task34 Architecture 4.
Imports world_wc, world_tl, and world_cre directly from task34/generator/core.py (SEED = 3404)
without redrawing any core stream, and writes all 13 CSV/XLSX files under task34/target/
(the 2 PDFs and 1 operational TXT are written by docs.py).

Zero construction tells (non-constant ID steps, varied parent SPV counts, varied branch counts,
no ISO dates beyond 2027-01-12, zero answer columns), lossless covariate precision (6 decimals),
realistic Layer 1 mess (mixed date/region formats and exact duplicate batch lines that clean
deterministically with zero figure drift), and full OOXML normalization via postprocess.py.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402

GRADE_LABELS = ("G1", "G2", "G3", "G4")


def _style_sheet(ws, headers, rows, widths, num_fmts=None):
    num_fmts = num_fmts or {}
    navy = PatternFill("solid", fgColor="1B365D")
    zebra = PatternFill("solid", fgColor="F8FAFC")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="111827")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    for ci, h in enumerate(headers, start=1):
        c = ws.cell(1, ci, h)
        c.font = f_hdr
        c.fill = navy
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr
    ws.row_dimensions[1].height = 24

    for ri, row in enumerate(rows, start=2):
        for ci, val in enumerate(row, start=1):
            c = ws.cell(ri, ci, val)
            c.font = f_body
            if ri % 2 == 1:
                c.fill = zebra
            c.border = bdr
            if ci in num_fmts:
                c.number_format = num_fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")

    for ci, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"


def _messy_region(reg, rng, p_mess=0.16):
    if rng.random() >= p_mess:
        return reg
    m = WD.REGION_META[reg]
    choices = [
        m["legacy_code"],
        m["core_alias"],
        reg.lower(),
        f" {reg} ",
        m["name"],
    ]
    return choices[int(rng.integers(0, len(choices)))]


def _messy_date(d_obj, rng, p_mess=0.14):
    if rng.random() >= p_mess:
        return d_obj.strftime("%Y-%m-%d")
    return d_obj.strftime("%d/%m/%Y")


def _write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(fieldnames)
        w.writerows(rows)


def _write_params_xlsx(out_dir, w1):
    wb = openpyxl.Workbook()

    # Sheet 1: APPROVED_2027 (binding)
    ws1 = wb.active
    ws1.title = "APPROVED_2027"
    h1 = [
        "policy_version", "governance_status", "approval_date", "region_code", "region_name",
        "net_lending_margin_2027_bps", "wc_sleeve_weight", "tl_sleeve_weight", "cre_sleeve_weight",
        "wc_lgd", "tl_lgd", "cre_lgd", "hurdle_net_spread_bps", "sleeve_allocation_sekm",
        "total_budget_sekm", "top_k_funded_desks", "macro_credit_stress_2027_baseline",
    ]
    r1 = []
    for reg in WD.REGIONS:
        r1.append([
            "APPROVED_2027", "BINDING", "2026-12-14", reg, WD.REGION_NAMES[reg],
            WD.FILED_MARGINS_BPS[reg], WD.W_WC, WD.W_TL, WD.W_CRE,
            WD.LGD_WC, WD.LGD_TL, WD.LGD_CRE, WD.HURDLE_BPS, WD.SLEEVE_SEKM,
            WD.BUDGET_SEKM, WD.TOP_K, WD.WC_MACRO[2027],
        ])
    _style_sheet(
        ws1, h1, r1,
        [16, 18, 13, 12, 14, 24, 15, 15, 16, 10, 10, 10, 20, 19, 17, 17, 26],
        num_fmts={
            6: "0.0", 7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00",
            13: "0.0", 14: "0.0", 15: "0.0", 16: "0", 17: "0.00",
        },
    )

    # Sheet 2: DRAFT_2026 (superseded working table)
    ws2 = wb.create_sheet("DRAFT_2026")
    r2 = []
    for reg in WD.REGIONS:
        r2.append([
            "DRAFT_2026", "SUPERSEDED_DRAFT", "2026-09-22", reg, WD.REGION_NAMES[reg],
            WD.DRAFT_2026_MARGINS_BPS[reg], 0.34, 0.36, 0.30,
            0.64, 0.58, 0.54, 190.0, 300.0, 900.0, 3, -0.15,
        ])
    _style_sheet(
        ws2, h1, r2,
        [16, 18, 13, 12, 14, 24, 15, 15, 16, 10, 10, 10, 20, 19, 17, 17, 26],
        num_fmts={
            6: "0.0", 7: "0.00", 8: "0.00", 9: "0.00", 10: "0.00", 11: "0.00", 12: "0.00",
            13: "0.0", 14: "0.0", 15: "0.0", 16: "0", 17: "0.00",
        },
    )

    # Sheet 3: WC_EXPANSION_PLAN_2027
    ws3 = wb.create_sheet("WC_EXPANSION_PLAN_2027")
    h3 = [
        "policy_version", "region_code", "region_name", "uc_tier",
        "planned_2027_new_facilities", "regional_tier_share_pct", "plan_approval_date",
    ]
    r3 = []
    for reg in WD.REGIONS:
        tot_r = sum(w1["cell_state"][(reg, ti)]["n_27"] for ti in range(3))
        for ti, tier in enumerate(WD.WC_TIERS):
            n27 = int(w1["cell_state"][(reg, ti)]["n_27"])
            r3.append([
                "APPROVED_2027", reg, WD.REGION_NAMES[reg], tier,
                n27, round(100.0 * n27 / tot_r, 2), "2026-12-14",
            ])
    _style_sheet(
        ws3, h3, r3,
        [16, 12, 14, 10, 24, 21, 18],
        num_fmts={5: "#,##0", 6: "0.00"},
    )

    # Sheet 4: REGIONAL_CROSSWALK
    ws4 = wb.create_sheet("REGIONAL_CROSSWALK")
    h4 = [
        "canonical_region_code", "region_name", "swedish_county",
        "legacy_branch_code", "core_system_alias", "desk_display_name",
    ]
    r4 = []
    for reg in WD.REGIONS:
        m = WD.REGION_META[reg]
        r4.append([reg, m["name"], m["county"], m["legacy_code"], m["core_alias"], m["city_alias"]])
    _style_sheet(ws4, h4, r4, [22, 14, 20, 19, 18, 18])

    out_path = os.path.join(out_dir, WD.FILES["params_xlsx"])
    wb.save(out_path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["params_xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["modelling_head"][0],
        last_by=WD.PERSONAS["ccro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Svealand 2027 SME Credit Expansion Book Parameters (SKH-CRD-2027)",
        excel=True,
        company=WD.ORG_NAME,
    )


def _write_wc_files(out_dir, w1, rng):
    # 1. sme_deposit_universe_2022_2026.csv (21 rows)
    uni_rows = []
    for reg in WD.REGIONS:
        for ti, tier in enumerate(WD.WC_TIERS):
            cs = w1["cell_state"][(reg, ti)]
            orig_22_26 = int(cs["n_orig_26"] - cs["n_pre22"])
            uni_rows.append([
                reg, WD.REGION_NAMES[reg], tier,
                int(cs["U"]), int(cs["n_pre22"]), orig_22_26, int(cs["n_rem_26"]),
                WD.BOOKS_CLOSE,
            ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["wc_universe_csv"]),
        [
            "region_code", "region_name", "uc_tier", "eligible_sme_count",
            "pre_2022_banked_count", "originated_2022_2026_count",
            "unbanked_dec2026_count", "as_of_date",
        ],
        uni_rows,
    )

    # 2. macro_credit_index_2022_2027.csv (quarterly 2022-2026 + annual actuals + 2027 policy baseline)
    q_offsets = {
        2022: (-0.06, -0.02, 0.03, 0.05),
        2023: (-0.07, 0.01, 0.04, 0.02),
        2024: (0.05, 0.04, -0.03, -0.06),
        2025: (0.08, 0.02, -0.04, -0.06),
        2026: (0.04, -0.01, -0.02, -0.01),
    }
    macro_rows = []
    for yr in WD.WC_YEARS:
        base = WD.WC_MACRO[yr]
        for qi, off in enumerate(q_offsets[yr], start=1):
            macro_rows.append([
                yr, f"{yr}-Q{qi}", "QUARTERLY_ACTUAL", f"{base + off:.4f}",
                "SKH_SME_CREDIT_STRESS_SE", "2027-01-05",
            ])
        macro_rows.append([
            yr, f"{yr}-FY", "ANNUAL_ACTUAL", f"{base:.4f}",
            "SKH_SME_CREDIT_STRESS_SE", "2027-01-05",
        ])
    macro_rows.append([
        2027, "2027-FY", "POLICY_BASELINE", f"{WD.WC_MACRO[2027]:.4f}",
        "SKH_CRD_2027_BASELINE", "2027-01-05",
    ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["macro_csv"]),
        ["calendar_year", "period_label", "period_type", "sme_credit_stress_index", "source_series", "as_of_date"],
        macro_rows,
    )

    # 3. wc_origination_waves_2022_2026.csv (~23,367 unique + ~1.1% exact duplicate batch lines)
    # Each FY2022..FY2026 annual expansion wave is booked in Q4 of performance_year - 1 (Oct 1..Dec 19)
    # so every facility completes its full 12-month default window strictly on or before 2026-12-19.
    bdays_by_yr = {yr: WD.swedish_q4_business_dates_in_year(yr - 1) for yr in WD.WC_YEARS}
    n_tot = len(w1["y"])
    # Group indices by (ri, ti, yr) preserving core.py exact origination sequence order!
    grouped = {}
    for idx in range(n_tot):
        key = (int(w1["reg_idx"][idx]), int(w1["tier_idx"][idx]), int(w1["yr"][idx]))
        grouped.setdefault(key, []).append(idx)

    fac_num = 104210
    wave_rows = []
    dup_rows = []
    for yr in WD.WC_YEARS:
        bdays = bdays_by_yr[yr]
        nb = len(bdays)
        for ri, reg in enumerate(WD.REGIONS):
            for ti, tier in enumerate(WD.WC_TIERS):
                idxs = grouped[(ri, ti, yr)]
                nw = len(idxs)
                for k, idx in enumerate(idxs):
                    fac_num += int(rng.integers(3, 19))
                    fid = f"WC-{yr}-{fac_num:07d}"
                    d_obj = bdays[min(nb - 1, int(k * nb / max(nw, 1)))]
                    sec = WD.SME_SECTORS[int(rng.integers(0, len(WD.SME_SECTORS)))]
                    lim = round(float(np.exp(rng.normal(1.05 - 0.14 * ti, 0.42))), 2)
                    lim = max(0.35, min(lim, 24.50))
                    row = [
                        fid,
                        _messy_date(d_obj, rng, p_mess=0.14),
                        yr,
                        _messy_region(reg, rng, p_mess=0.17),
                        tier,
                        sec,
                        f"{lim:.2f}",
                        f"{float(w1['uc'][idx]):.6f}",
                        f"{float(w1['eq'][idx]):.6f}",
                        int(w1["y"][idx]),
                        "2027-01-05",
                    ]
                    wave_rows.append(row)
                    if rng.random() < 0.011:
                        dup = list(row)
                        dup[10] = "2027-01-06"
                        dup_rows.append(dup)

    all_wave_rows = wave_rows + dup_rows
    perm = rng.permutation(len(all_wave_rows))
    all_wave_rows = [all_wave_rows[i] for i in perm]
    _write_csv(
        os.path.join(out_dir, WD.FILES["wc_waves_csv"]),
        [
            "facility_id", "origination_date", "performance_year", "region_code", "uc_tier",
            "sector_code", "facility_limit_sekm", "uc_score_z", "equity_ratio_z",
            "default_12m_ind", "extract_pull_date",
        ],
        all_wave_rows,
    )

    # 4. sme_unbanked_pool_2026q4.csv (87,730 rows; strictly increasing deposit_account_id within cell
    # preserves exact core.py uc_rem/eq_rem ordering while rows on disk are shuffled naturally)
    acct_num = 5001120
    unb_rows = []
    for reg in WD.REGIONS:
        for ti, tier in enumerate(WD.WC_TIERS):
            cs = w1["cell_state"][(reg, ti)]
            uc_arr = cs["uc_rem"]
            eq_arr = cs["eq_rem"]
            n_rem = len(uc_arr)
            steps = rng.integers(4, 23, size=n_rem)
            secs = rng.integers(0, len(WD.SME_SECTORS), size=n_rem)
            bals = np.clip(np.exp(rng.normal(0.55 - 0.12 * ti, 0.55, size=n_rem)), 0.12, 38.0)
            for j in range(n_rem):
                acct_num += int(steps[j])
                unb_rows.append([
                    f"DEP-{acct_num:08d}",
                    reg,
                    tier,
                    WD.SME_SECTORS[int(secs[j])],
                    f"{float(uc_arr[j]):.6f}",
                    f"{float(eq_arr[j]):.6f}",
                    f"{float(bals[j]):.2f}",
                    WD.BOOKS_CLOSE,
                ])
    perm_u = rng.permutation(len(unb_rows))
    unb_rows = [unb_rows[i] for i in perm_u]
    _write_csv(
        os.path.join(out_dir, WD.FILES["wc_unbanked_csv"]),
        [
            "deposit_account_id", "region_code", "uc_tier", "sector_code",
            "uc_score_z", "equity_ratio_z", "avg_deposit_balance_sekm", "snapshot_date",
        ],
        unb_rows,
    )
    return {
        "wc_waves_unique": len(wave_rows),
        "wc_waves_raw": len(all_wave_rows),
        "wc_unbanked_rows": len(unb_rows),
    }


def _write_tl_files(out_dir, w2, rng):
    # 1. tl_quarterly_ratings_2022_2025.csv (109,353 unique + ~0.8% exact duplicates)
    paths = core._PATHS
    loan_num = 2100400
    hist_rows = []
    dup_rows = []
    for yr in (2022, 2023, 2024, 2025):
        for reg in WD.REGIONS:
            c256 = w2["hist_counts"][(yr, reg)]
            d256 = w2["hist_defs"][(yr, reg)]
            reg_chunk = []
            for pidx in range(256):
                cnt = int(c256[pidx])
                if cnt == 0:
                    continue
                n_def = int(d256[pidx])
                g0, g1, g2, g3 = (GRADE_LABELS[int(x)] for x in paths[pidx])
                y_flags = np.zeros(cnt, dtype=int)
                if n_def > 0:
                    y_flags[:n_def] = 1
                rng.shuffle(y_flags)
                for yv in y_flags:
                    reg_chunk.append((g0, g1, g2, g3, int(yv)))
            rng.shuffle(reg_chunk)
            steps = rng.integers(3, 17, size=len(reg_chunk))
            secs = rng.integers(0, len(WD.SME_SECTORS), size=len(reg_chunk))
            princs = np.clip(np.exp(rng.normal(1.65, 0.58, size=len(reg_chunk))), 0.45, 65.0)
            for k, (g0, g1, g2, g3, yv) in enumerate(reg_chunk):
                loan_num += int(steps[k])
                row = [
                    f"TL-{yr}-{loan_num:08d}",
                    yr,
                    _messy_region(reg, rng, p_mess=0.14),
                    WD.SME_SECTORS[int(secs[k])],
                    f"{float(princs[k]):.2f}",
                    g0, g1, g2, g3,
                    yv,
                    "2027-01-06",
                ]
                hist_rows.append(row)
                if rng.random() < 0.008:
                    dup = list(row)
                    dup[10] = "2027-01-07"
                    dup_rows.append(dup)

    all_hist = hist_rows + dup_rows
    perm_h = rng.permutation(len(all_hist))
    all_hist = [all_hist[i] for i in perm_h]
    _write_csv(
        os.path.join(out_dir, WD.FILES["tl_hist_csv"]),
        [
            "loan_id", "cohort_year", "region_code", "sector_code", "principal_sekm",
            "rating_q1", "rating_q2", "rating_q3", "rating_q4",
            "default_next_12m", "extract_pull_date",
        ],
        all_hist,
    )

    # 2. tl_quarterly_ratings_2026.csv (28,775 unique active loans, NO default label)
    loan26_num = 8100250
    rows_26 = []
    dup_26 = []
    for reg in WD.REGIONS:
        c256 = w2["c2026"][reg]
        reg_chunk = []
        for pidx in range(256):
            cnt = int(c256[pidx])
            if cnt == 0:
                continue
            g0, g1, g2, g3 = (GRADE_LABELS[int(x)] for x in paths[pidx])
            for _ in range(cnt):
                reg_chunk.append((g0, g1, g2, g3))
        rng.shuffle(reg_chunk)
        steps = rng.integers(3, 19, size=len(reg_chunk))
        secs = rng.integers(0, len(WD.SME_SECTORS), size=len(reg_chunk))
        princs = np.clip(np.exp(rng.normal(1.68, 0.56, size=len(reg_chunk))), 0.45, 68.0)
        for k, (g0, g1, g2, g3) in enumerate(reg_chunk):
            loan26_num += int(steps[k])
            row = [
                f"TL-2026-{loan26_num:08d}",
                2026,
                _messy_region(reg, rng, p_mess=0.12),
                WD.SME_SECTORS[int(secs[k])],
                f"{float(princs[k]):.2f}",
                g0, g1, g2, g3,
                "2027-01-07",
            ]
            rows_26.append(row)
            if rng.random() < 0.007:
                dup = list(row)
                dup[9] = "2027-01-08"
                dup_26.append(dup)

    all_26 = rows_26 + dup_26
    perm_26 = rng.permutation(len(all_26))
    all_26 = [all_26[i] for i in perm_26]
    _write_csv(
        os.path.join(out_dir, WD.FILES["tl_2026_csv"]),
        [
            "loan_id", "cohort_year", "region_code", "sector_code", "principal_sekm",
            "rating_q1", "rating_q2", "rating_q3", "rating_q4", "extract_pull_date",
        ],
        all_26,
    )
    return {
        "tl_hist_unique": len(hist_rows),
        "tl_hist_raw": len(all_hist),
        "tl_2026_unique": len(rows_26),
        "tl_2026_raw": len(all_26),
    }


def _quarter_label(snapshot_yr, dq):
    yr = snapshot_yr + 1 + (dq - 1) // 4
    q = ((dq - 1) % 4) + 1
    return f"{yr}-Q{q}"


def _write_cre_files(out_dir, w3, rng):
    """Export CRE SPV history, active 2026Q4 SPV book, parent-group register, and Nordic debt
    maturity schedule. Splits 16-SPV core blocks into realistically varied parent group sizes
    (3 to 16 SPVs) with independent SEK M balance-sheet scales while preserving exact mat_r and
    cap_r ratios (< 1e-7) so every Step 3 figure, variant, and F3 diagnostic reproduces identically.
    """
    partitions = [
        (16,), (10, 6), (9, 7), (11, 5), (12, 4), (8, 5, 3), (7, 5, 4), (6, 6, 4), (13, 3),
    ]
    part_probs = [0.10, 0.16, 0.16, 0.14, 0.12, 0.10, 0.10, 0.07, 0.05]

    parent_rows = []
    mat_rows = []
    hist_spv_rows = []
    hist_spv_dups = []
    book26_spv_rows = []

    pg_num = 301100
    spv_num = 602200
    sch_num = 900150
    parent_name_idx = 0

    def process_block_set(d, is_hist):
        nonlocal pg_num, spv_num, sch_num, parent_name_idx
        n_rows = len(d["ltv"])
        assert n_rows % core.CRE_SPVS_PER_PARENT == 0
        n_blocks = n_rows // core.CRE_SPVS_PER_PARENT
        for bi in range(n_blocks):
            start = bi * core.CRE_SPVS_PER_PARENT
            ri = int(d["reg_idx"][start])
            reg = WD.REGIONS[ri]
            snap_yr = int(d["yr"][start]) if is_hist else 2026
            mat_r = d["mat_r"][start]
            cap_r = float(d["cap_r"][start])

            part = partitions[int(rng.choice(len(partitions), p=part_probs))]
            cursor = start
            for sz in part:
                pg_num += int(rng.integers(3, 15))
                pg_id = f"PG-{snap_yr}-{pg_num:07d}"
                pg_name = WD.make_parent_name(parent_name_idx, reg, rng)
                parent_name_idx += 1
                assets = round(float(rng.uniform(340.0, 1280.0)), 2)
                liq = round(assets * cap_r, 6)
                parent_rows.append([
                    pg_id, pg_name, snap_yr, reg,
                    f"{assets:.2f}", f"{liq:.6f}",
                    f"{snap_yr}-12-31",
                ])

                # Quarterly maturities for dq = 1..8 (large walls split across Nordic bond + bank syndicate)
                for dq in range(1, 9):
                    tot_m = round(assets * float(mat_r[dq - 1]), 6)
                    q_lbl = _quarter_label(snap_yr, dq)
                    if float(mat_r[dq - 1]) >= 0.14:
                        bond_sh = float(rng.uniform(0.62, 0.84))
                        bond_amt = round(tot_m * bond_sh, 6)
                        bank_amt = round(tot_m - bond_amt, 6)
                        for inst, amt in (("NORDIC_CORPORATE_BOND", bond_amt), ("SYNDICATED_BANK_FACILITY", bank_amt)):
                            sch_num += int(rng.integers(2, 13))
                            mat_rows.append([
                                f"NDS-{sch_num:08d}", pg_id, snap_yr, dq, q_lbl,
                                inst, f"{amt:.6f}", f"{snap_yr}-12-31",
                            ])
                    else:
                        inst = "BANK_TERM_AMORTISATION" if (dq % 2 == 1) else "SENIOR_SECURED_FACILITY"
                        sch_num += int(rng.integers(2, 13))
                        mat_rows.append([
                            f"NDS-{sch_num:08d}", pg_id, snap_yr, dq, q_lbl,
                            inst, f"{tot_m:.6f}", f"{snap_yr}-12-31",
                        ])

                for j in range(cursor, cursor + sz):
                    spv_num += int(rng.integers(3, 19))
                    ptype = WD.CRE_PROPERTY_TYPES[int(rng.integers(0, len(WD.CRE_PROPERTY_TYPES)))]
                    if is_hist:
                        row = [
                            f"SPV-{snap_yr}-{spv_num:08d}",
                            pg_id,
                            _messy_region(reg, rng, p_mess=0.12),
                            snap_yr,
                            ptype,
                            f"{float(d['ltv'][j]):.6f}",
                            f"{float(d['dscr'][j]):.6f}",
                            int(d["own_mat"][j]),
                            int(d["y"][j]),
                            "2027-01-08",
                        ]
                        hist_spv_rows.append(row)
                        if rng.random() < 0.008:
                            dup = list(row)
                            dup[9] = "2027-01-09"
                            hist_spv_dups.append(dup)
                    else:
                        book26_spv_rows.append([
                            f"SPV-2026-{spv_num:08d}",
                            pg_id,
                            reg,
                            2026,
                            ptype,
                            f"{float(d['ltv'][j]):.6f}",
                            f"{float(d['dscr'][j]):.6f}",
                            int(d["own_mat"][j]),
                            "PERFORMING",
                            WD.BOOKS_CLOSE,
                        ])
                cursor += sz

    process_block_set(w3["hist"], is_hist=True)
    process_block_set(w3["book27"], is_hist=False)

    all_hist_spv = hist_spv_rows + hist_spv_dups
    for lst in (parent_rows, mat_rows, all_hist_spv, book26_spv_rows):
        perm = rng.permutation(len(lst))
        lst[:] = [lst[i] for i in perm]

    _write_csv(
        os.path.join(out_dir, WD.FILES["cre_parents_csv"]),
        [
            "parent_group_id", "parent_group_name", "snapshot_year", "region_code",
            "consolidated_assets_sekm", "refinancing_liquidity_sekm", "as_of_date",
        ],
        parent_rows,
    )
    _write_csv(
        os.path.join(out_dir, WD.FILES["cre_maturity_csv"]),
        [
            "schedule_entry_id", "parent_group_id", "snapshot_year", "forward_quarter_idx",
            "maturity_quarter", "instrument_type", "maturity_amount_sekm", "as_of_date",
        ],
        mat_rows,
    )
    _write_csv(
        os.path.join(out_dir, WD.FILES["cre_hist_csv"]),
        [
            "spv_id", "parent_group_id", "region_code", "snapshot_year", "property_type",
            "ltv_z", "dscr_z", "own_spv_maturing_12m", "default_next_12m", "extract_pull_date",
        ],
        all_hist_spv,
    )
    _write_csv(
        os.path.join(out_dir, WD.FILES["cre_book26_csv"]),
        [
            "spv_id", "parent_group_id", "region_code", "snapshot_year", "property_type",
            "ltv_z", "dscr_z", "own_spv_maturing_2027", "performing_status", "snapshot_date",
        ],
        book26_spv_rows,
    )
    return {
        "cre_hist_unique": len(hist_spv_rows),
        "cre_hist_raw": len(all_hist_spv),
        "cre_book26_rows": len(book26_spv_rows),
        "cre_parents_rows": len(parent_rows),
        "cre_maturity_rows": len(mat_rows),
    }


def _write_distractors(out_dir, rng):
    # Distractor 1: branch_staffing_and_premises_2026.csv
    munis = {
        "UPP": ["Uppsala Centrum", "Enkoping", "Knivsta", "Tierp", "Osthammar", "Balsta"],
        "LNK": ["Linkoping Centrum", "Norrkoping", "Motala", "Mjolby", "Finspang", "Soderkoping", "Atvidaberg"],
        "MLM": ["Malmo Stortorget", "Lund", "Helsingborg", "Kristianstad", "Trelleborg", "Landskrona", "Ystad", "Angelholm"],
        "UME": ["Umea Vastra", "Skelleftea", "Lycksele", "Vannas"],
        "ORB": ["Orebro Drottninggatan", "Karlskoga", "Kumla", "Lindesberg", "Hallsberg"],
        "JNK": ["Jonkoping Ostra", "Varnamo", "Nassjo", "Tranas", "Vetlanda", "Eksjo", "Gislaved"],
        "KRL": ["Karlstad Tingvallastaden", "Arvika", "Kristinehamn", "Saffle", "Sunne"],
    }
    b_rows = []
    bid = 4100
    for reg in WD.REGIONS:
        for muni in munis[reg]:
            bid += int(rng.integers(4, 21))
            fte_c = int(rng.integers(7, 29))
            fte_o = int(rng.integers(4, 18))
            sqm = int(rng.integers(240, 1180))
            cost_k = round(sqm * float(rng.uniform(2.15, 3.85)), 1)
            exp_yr = int(rng.integers(2028, 2033))
            exp_q = int(rng.integers(1, 5))
            b_rows.append([
                f"BR-{bid:05d}", reg, muni, fte_c, fte_o, sqm,
                f"{cost_k:.1f}", f"{exp_yr}-Q{exp_q}", WD.BOOKS_CLOSE,
            ])
    rng.shuffle(b_rows)
    _write_csv(
        os.path.join(out_dir, WD.FILES["dist_branch_csv"]),
        [
            "branch_office_id", "region_code", "municipality", "fte_commercial_staff",
            "fte_operations_staff", "leased_area_sqm", "annual_premises_cost_sekk",
            "lease_expiry_quarter", "report_date",
        ],
        b_rows,
    )

    # Distractor 2: retail_mortgage_arrears_benchmark_2026.xlsx
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "RESIDENTIAL_ARREARS_2026"
    h1 = [
        "report_month", "region_code", "region_name", "retail_mortgage_book_sekm",
        "arrears_30d_pct", "arrears_60d_pct", "arrears_90d_pct", "avg_variable_mortgage_rate_pct",
    ]
    r1 = []
    base_bk = {"UPP": 14820, "LNK": 12640, "MLM": 19310, "UME": 9480, "ORB": 10720, "JNK": 11590, "KRL": 8910}
    for mo in range(1, 13):
        ym = f"2026-{mo:02d}"
        rate_base = 3.82 - 0.045 * (mo - 1)
        for reg in WD.REGIONS:
            bk = round(base_bk[reg] * (1.0 + 0.002 * mo + float(rng.normal(0, 0.004))), 1)
            a30 = round(float(rng.uniform(0.58, 0.94)), 3)
            a60 = round(a30 * float(rng.uniform(0.42, 0.56)), 3)
            a90 = round(a60 * float(rng.uniform(0.38, 0.52)), 3)
            rt = round(rate_base + float(rng.normal(0, 0.04)), 2)
            r1.append([ym, reg, WD.REGION_NAMES[reg], bk, a30, a60, a90, rt])
    _style_sheet(
        ws1, h1, r1, [14, 12, 14, 24, 15, 15, 15, 26],
        num_fmts={4: "#,##0.0", 5: "0.000", 6: "0.000", 7: "0.000", 8: "0.00"},
    )

    ws2 = wb.create_sheet("LTV_BAND_SUMMARY")
    h2 = ["region_code", "region_name", "mortgage_ltv_band", "loan_count", "book_balance_sekm", "arrears_90d_pct"]
    bands = [("0-50%", 0.28, 0.06), ("50-65%", 0.27, 0.11), ("65-75%", 0.23, 0.18), ("75-85%", 0.17, 0.29), ("85%+", 0.05, 0.44)]
    r2 = []
    for reg in WD.REGIONS:
        tot_b = base_bk[reg]
        for blbl, sh, a90_b in bands:
            bal = round(tot_b * sh * float(rng.uniform(0.95, 1.05)), 1)
            cnt = int(round(bal / float(rng.uniform(2.15, 2.75))))
            r2.append([reg, WD.REGION_NAMES[reg], blbl, cnt, bal, round(a90_b * float(rng.uniform(0.85, 1.18)), 3)])
    _style_sheet(
        ws2, h2, r2, [12, 14, 18, 13, 18, 16],
        num_fmts={4: "#,##0", 5: "#,##0.0", 6: "0.000"},
    )

    out_path = os.path.join(out_dir, WD.FILES["dist_mortgage_xlsx"])
    wb.save(out_path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["dist_mortgage_xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["corp_dir"][0],
        last_by=WD.PERSONAS["corp_dir"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Swedish Retail Residential Mortgage Arrears Benchmark 2026",
        excel=True,
        company=WD.ORG_NAME,
    )


def build_pack(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    w1 = core.world_wc(WD.SEED)
    w2 = core.world_tl(WD.SEED)
    w3 = core.world_cre(WD.SEED)

    rng_p = np.random.default_rng(WD.SEED + 9100)
    _write_params_xlsx(out_dir, w1)
    wc_info = _write_wc_files(out_dir, w1, rng_p)
    tl_info = _write_tl_files(out_dir, w2, rng_p)
    cre_info = _write_cre_files(out_dir, w3, rng_p)
    _write_distractors(out_dir, rng_p)

    # Historical raw default rates computed directly from the worlds for close_out_summary_2026.pdf
    closeout_stats = {}
    for ri, reg in enumerate(WD.REGIONS):
        m_wc_2526 = (w1["reg_idx"] == ri) & (w1["yr"] >= 2025)
        wc_2526 = 100.0 * float(w1["y"][m_wc_2526].mean())
        wc_26 = 100.0 * float(w1["y"][(w1["reg_idx"] == ri) & (w1["yr"] == 2026)].mean())
        tl_2425 = 100.0 * float((w2["hist_defs"][(2024, reg)] + w2["hist_defs"][(2025, reg)]).sum()) / float(
            (w2["hist_counts"][(2024, reg)] + w2["hist_counts"][(2025, reg)]).sum()
        )
        tl_25 = 100.0 * float(w2["hist_defs"][(2025, reg)].sum()) / float(w2["hist_counts"][(2025, reg)].sum())
        h3 = w3["hist"]
        cre_2425 = 100.0 * float(h3["y"][(h3["reg_idx"] == ri) & (h3["yr"] >= 2024)].mean())
        cre_25 = 100.0 * float(h3["y"][(h3["reg_idx"] == ri) & (h3["yr"] == 2025)].mean())
        closeout_stats[reg] = {
            "wc_2025_2026_pd_pct": wc_2526,
            "wc_2026_pd_pct": wc_26,
            "tl_2024_2025_pd_pct": tl_2425,
            "tl_2025_pd_pct": tl_25,
            "cre_2024_2025_pd_pct": cre_2425,
            "cre_2025_pd_pct": cre_25,
            "wc_unbanked_dec26": sum(int(w1["cell_state"][(reg, ti)]["n_rem_26"]) for ti in range(3)),
            "tl_active_2026": int(w2["c2026"][reg].sum()),
            "cre_active_2026": int(np.sum(w3["book27"]["reg_idx"] == ri)),
        }

    return {
        "wc": wc_info,
        "tl": tl_info,
        "cre": cre_info,
        "closeout_stats": closeout_stats,
    }


if __name__ == "__main__":
    res = build_pack()
    print("Pack CSV/XLSX built cleanly:", {k: v for k, v in res.items() if k != "closeout_stats"})
