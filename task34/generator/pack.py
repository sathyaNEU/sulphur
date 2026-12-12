#!/usr/bin/env python3
"""task34/generator/pack.py: Build all CSV and XLSX files under task34/target/ directly from
core.world_wc(SEED, return_events=True), core.world_tl(SEED), and core.world_cre(SEED).

Zero random stream redraws, zero hyphenated entity IDs, zero legacy crosswalks, zero DRAFT_2026.
All sequential entity IDs and distractor schedules iterate in strict alphabetical desk order
(JNK, KRL, LNK, MLM, ORB, UME, UPP) so no file leaks internal ordering.
Layer 1 mess (exact duplicate export batches, whitespace/case desk codes, mixed ISO/DMY dates,
and unlabelled distractors) is strictly neutral to every graded figure.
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
ALPHA_REGIONS = sorted(WD.REGIONS)
REG_TO_IDX = {r: i for i, r in enumerate(WD.REGIONS)}


def _write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(fieldnames)
        w.writerows(rows)


def _messy_region(reg, rng, p_mess=0.14):
    """Layer 1 whitespace and case variations of canonical 3-letter desk codes (no crosswalk needed)."""
    if rng.random() >= p_mess:
        return reg
    variants = [
        reg.lower(),
        reg.capitalize(),
        f" {reg}",
        f"{reg} ",
        f" {reg.lower()} ",
        f"  {reg}",
    ]
    return variants[int(rng.integers(0, len(variants)))]


def _format_date(d_obj, rng, p_dmy=0.06):
    if rng.random() < p_dmy:
        return d_obj.strftime("%d/%m/%Y")
    return d_obj.strftime("%Y-%m-%d")


def _style_sheet(ws, headers, rows, widths, num_fmts=None):
    num_fmts = num_fmts or {}
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111827")
    zebra = PatternFill("solid", fgColor="F5F7FA")
    thin = Side(style="thin", color="D1D5DB")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for ci, h in enumerate(headers, start=1):
        c = ws.cell(1, ci, h)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[1].height = 24

    for ri, row in enumerate(rows, start=2):
        for ci, val in enumerate(row, start=1):
            c = ws.cell(ri, ci, val)
            c.font = body_font
            if ri % 2 == 1:
                c.fill = zebra
            c.border = border
            if ci in num_fmts:
                c.number_format = num_fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
    for ci, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"


def _write_params_xlsx(out_dir):
    """Write authoritative book_parameters_2027.xlsx with three clean sheets:
    DESK_MARGINS, SLEEVE_WEIGHTS_LGD, and MACRO_BASELINE_2027.
    Zero REGIONAL_CROSSWALK tab, zero DRAFT_2026 rows, and neutral max_funded_desk_count key.
    """
    wb = openpyxl.Workbook()

    # Sheet 1: DESK_MARGINS (alphabetical by desk code)
    ws1 = wb.active
    ws1.title = "DESK_MARGINS"
    h1 = ["region_desk", "region_name", "swedish_county", "margin_2027_bps", "min_spread_screen_bps"]
    r1 = []
    for reg in ALPHA_REGIONS:
        r1.append([
            reg,
            WD.REGION_NAMES[reg],
            WD.REGION_COUNTIES[reg],
            WD.FILED_MARGINS[reg],
            WD.HURDLE_BPS,
        ])
    _style_sheet(ws1, h1, r1, [14, 16, 20, 18, 22], num_fmts={4: "0.0", 5: "0.0"})

    # Sheet 2: SLEEVE_WEIGHTS_LGD
    ws2 = wb.create_sheet("SLEEVE_WEIGHTS_LGD")
    h2 = ["book_code", "book_name", "sleeve_weight", "lgd", "el_bps_per_1pct_pd"]
    r2 = [
        ["WC", "SME Working-Capital Overdraft Book", WD.W_WC, WD.LGD_WC, round(100.0 * WD.W_WC * WD.LGD_WC, 2)],
        ["TL", "Active SME Term-Loan Portfolio", WD.W_TL, WD.LGD_TL, round(100.0 * WD.W_TL * WD.LGD_TL, 2)],
        ["CRE", "Commercial Real Estate SPV Book", WD.W_CRE, WD.LGD_CRE, round(100.0 * WD.W_CRE * WD.LGD_CRE, 2)],
    ]
    _style_sheet(ws2, h2, r2, [12, 36, 15, 10, 20], num_fmts={3: "0.00", 4: "0.00", 5: "0.00"})

    # Sheet 3: MACRO_BASELINE_2027
    ws3 = wb.create_sheet("MACRO_BASELINE_2027")
    h3 = ["parameter_key", "value", "unit", "effective_window", "brief_reference"]
    r3 = [
        ["M_2027", 0.00, "index_z", "FY2027", f"{WD.BRIEF_CODE} Sec 3.1"],
        ["budget_sekm", WD.BUDGET_SEKM, "SEK_million", "FY2027", f"{WD.BRIEF_CODE} Sec 2.1"],
        ["sleeve_sekm", WD.SLEEVE_SEKM, "SEK_million", "FY2027", f"{WD.BRIEF_CODE} Sec 2.1"],
        ["max_funded_desk_count", WD.TOP_K, "desks", "FY2027", f"{WD.BRIEF_CODE} Sec 2.1"],
        ["min_net_spread_bps", WD.HURDLE_BPS, "bps", "FY2027", f"{WD.BRIEF_CODE} Sec 2.1"],
        ["books_close_date", WD.BOOKS_CLOSE, "ISO_date", "FY2026_close", f"{WD.BRIEF_CODE} Sec 1.2"],
        ["archive_freeze_date", WD.AS_OF, "ISO_date", "Jan_2027_freeze", f"{WD.BRIEF_CODE} Sec 4.2"],
    ]
    _style_sheet(ws3, h3, r3, [24, 16, 16, 18, 22])
    for ri in (2, 3, 4, 6):
        ws3.cell(ri, 2).number_format = "0.00" if ri == 2 else "0.0"
        ws3.cell(ri, 2).alignment = Alignment(horizontal="right", vertical="center")
    ws3.cell(5, 2).number_format = "0"
    ws3.cell(5, 2).alignment = Alignment(horizontal="right", vertical="center")

    out_path = os.path.join(out_dir, WD.FILES["params_xlsx"])
    wb.save(out_path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["params_xlsx"]]
    postprocess.normalize_ooxml(
        out_path,
        creator=WD.PERSONAS["modelling_head"][0],
        last_by=WD.PERSONAS["ccro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Svealand 2027 Regional SME Lending Margins and Allocation Parameters",
        excel=True,
        company=WD.ORG_NAME,
    )


def _write_macro_csv(out_dir):
    """Write macro_credit_index_2022_2027.csv matching core.WC_MACRO_PERF exactly for 2023-2027."""
    rows = [
        [2022, "0.08", "0.12", "0.16", "0.20", "0.14", "REALIZED"],
        [2023, "0.24", "0.31", "0.35", "0.38", f"{core.WC_MACRO_PERF[2023]:.2f}", "REALIZED"],
        [2024, "0.46", "0.44", "0.41", "0.37", f"{core.WC_MACRO_PERF[2024]:.2f}", "REALIZED"],
        [2025, "0.18", "0.10", "0.01", "-0.05", f"{core.WC_MACRO_PERF[2025]:.2f}", "REALIZED"],
        [2026, "-0.12", "-0.16", "-0.20", "-0.24", f"{core.WC_MACRO_PERF[2026]:.2f}", "REALIZED"],
        [2027, "0.00", "0.00", "0.00", "0.00", f"{core.WC_MACRO_PERF[2027]:.2f}", "BASELINE_2027"],
    ]
    _write_csv(
        os.path.join(out_dir, WD.FILES["macro_csv"]),
        [
            "calendar_year", "q1_index", "q2_index", "q3_index", "q4_index",
            "annual_credit_stress_index", "status",
        ],
        rows,
    )


def _write_wc_files(out_dir, w1, rng):
    """Emit Archive 1 working-capital files directly from world_wc(SEED, return_events=True)
    with sequential IDs assigned strictly in alphabetical desk order (JNK..UPP).
    """
    h = w1["hist"]
    b27 = w1["book27"]
    n_h = len(h["y"])
    n_27 = len(b27["y"])

    fac_num = 1004200
    frm_num = 2011500
    clr_num = 50001000

    closed_rows = []
    closed_dups = []
    active_rows = []
    active_dups = []
    flow_rows = []
    flow_dups = []

    def emit_clearing_for_firm(firm_id, syr, sup_pair, tax_pair):
        nonlocal clr_num
        yr_days = 366 if syr == 2024 else 365
        jan1 = dt.date(syr, 1, 1)
        sup_tot = 0
        tax_tot = 0

        for doy, amt in zip(sup_pair[0], sup_pair[1]):
            clr_num += int(rng.integers(2, 11))
            amt_i = int(round(amt))
            sup_tot += amt_i
            cdate = jan1 + dt.timedelta(days=int(doy) - 1)
            row = [
                f"CLR{clr_num:08d}",
                firm_id,
                syr,
                _format_date(cdate, rng, p_dmy=0.05),
                "SUPPLIER_SETTLEMENT",
                amt_i,
                "2027-01-04",
            ]
            flow_rows.append(row)
            if rng.random() < 0.0055:
                dup = list(row)
                dup[6] = "2027-01-05"
                flow_dups.append(dup)

        for doy, amt in zip(tax_pair[0], tax_pair[1]):
            clr_num += int(rng.integers(2, 11))
            amt_i = int(round(amt))
            tax_tot += amt_i
            cdate = jan1 + dt.timedelta(days=int(doy) - 1)
            row = [
                f"CLR{clr_num:08d}",
                firm_id,
                syr,
                _format_date(cdate, rng, p_dmy=0.05),
                "TAX_REMITTANCE",
                amt_i,
                "2027-01-04",
            ]
            flow_rows.append(row)
            if rng.random() < 0.0055:
                dup = list(row)
                dup[6] = "2027-01-05"
                flow_dups.append(dup)

        n_rec = int(rng.choice([1, 2, 3], p=[0.52, 0.34, 0.14]))
        tot_rec = max(50000, int(round((sup_tot + tax_tot) * float(rng.uniform(1.03, 1.28)))))
        raw_w = rng.uniform(0.6, 1.4, size=n_rec)
        raw_w /= raw_w.sum()
        rec_doys = sorted(rng.choice(np.arange(14, yr_days - 4), size=n_rec, replace=False).tolist())
        rem = tot_rec
        for k_r, rdoy in enumerate(rec_doys):
            clr_num += int(rng.integers(2, 11))
            if k_r == n_rec - 1:
                ramt = max(10000, rem)
            else:
                ramt = max(10000, int(round(tot_rec * float(raw_w[k_r]))))
                rem -= ramt
            cdate = jan1 + dt.timedelta(days=int(rdoy) - 1)
            row = [
                f"CLR{clr_num:08d}",
                firm_id,
                syr,
                _format_date(cdate, rng, p_dmy=0.05),
                "OPERATING_RECEIPT",
                ramt,
                "2027-01-04",
            ]
            flow_rows.append(row)
            if rng.random() < 0.004:
                dup = list(row)
                dup[6] = "2027-01-05"
                flow_dups.append(dup)

    # Closed 2022-2025 snapshots in strict alphabetical desk order per snapshot year
    fac_steps_h = rng.integers(3, 19, size=n_h)
    frm_steps_h = rng.integers(4, 23, size=n_h)
    sec_h = rng.integers(0, len(WD.SME_SECTORS), size=n_h)
    step_k = 0
    for syr in (2022, 2023, 2024, 2025):
        sdate = dt.date(syr, 12, 31)
        for reg in ALPHA_REGIONS:
            ri = REG_TO_IDX[reg]
            idxs = np.where((h["snap_yr"] == syr) & (h["reg_idx"] == ri))[0]
            for i in idxs:
                fac_num += int(fac_steps_h[step_k])
                frm_num += int(frm_steps_h[step_k])
                sec_code = WD.SME_SECTORS[int(sec_h[step_k])]
                step_k += 1
                fac_id = f"FAC{fac_num:07d}"
                firm_id = f"FRM{frm_num:07d}"
                pyr = int(h["perf_yr"][i])
                row = [
                    fac_id,
                    firm_id,
                    _messy_region(reg, rng, p_mess=0.14),
                    syr,
                    pyr,
                    _format_date(sdate, rng, p_dmy=0.06),
                    sec_code,
                    int(round(h["limit_sek"][i])),
                    int(round(h["net_drawn_sek"][i])),
                    f"{float(h['uc'][i]):.4f}",
                    f"{float(h['eq'][i]):.4f}",
                    int(h["y"][i]),
                    "2027-01-04",
                ]
                closed_rows.append(row)
                if rng.random() < 0.012:
                    dup = list(row)
                    dup[12] = "2027-01-05"
                    closed_dups.append(dup)
                emit_clearing_for_firm(firm_id, syr, h["sup_events"][i], h["tax_events"][i])

    # Active 2026Q4 performing overdraft lines in strict alphabetical desk order
    fac_steps_27 = rng.integers(3, 19, size=n_27)
    frm_steps_27 = rng.integers(4, 23, size=n_27)
    sec_27 = rng.integers(0, len(WD.SME_SECTORS), size=n_27)
    sdate_26 = dt.date(2026, 12, 31)
    step_k = 0
    for reg in ALPHA_REGIONS:
        ri = REG_TO_IDX[reg]
        idxs = np.where(b27["reg_idx"] == ri)[0]
        for i in idxs:
            fac_num += int(fac_steps_27[step_k])
            frm_num += int(frm_steps_27[step_k])
            sec_code = WD.SME_SECTORS[int(sec_27[step_k])]
            step_k += 1
            fac_id = f"FAC{fac_num:07d}"
            firm_id = f"FRM{frm_num:07d}"
            row = [
                fac_id,
                firm_id,
                _messy_region(reg, rng, p_mess=0.12),
                2026,
                _format_date(sdate_26, rng, p_dmy=0.05),
                sec_code,
                int(round(b27["limit_sek"][i])),
                int(round(b27["net_drawn_sek"][i])),
                f"{float(b27['uc'][i]):.4f}",
                f"{float(b27['eq'][i]):.4f}",
                "PERFORMING",
                "2027-01-05",
            ]
            active_rows.append(row)
            if rng.random() < 0.010:
                dup = list(row)
                dup[11] = "2027-01-05"
                dup[2] = reg
                active_dups.append(dup)
            emit_clearing_for_firm(firm_id, 2026, b27["sup_events"][i], b27["tax_events"][i])

    all_closed = closed_rows + closed_dups
    all_active = active_rows + active_dups
    all_flows = flow_rows + flow_dups

    for lst in (all_closed, all_active, all_flows):
        perm = rng.permutation(len(lst))
        lst[:] = [lst[idx] for idx in perm]

    _write_csv(
        os.path.join(out_dir, WD.FILES["wc_closed_csv"]),
        [
            "facility_id", "firm_id", "region_desk", "snapshot_year", "performance_year",
            "snapshot_date", "sector_code", "committed_limit_sek", "net_drawn_sek",
            "uc_score_z", "equity_ratio_z", "default_12m", "extract_pull_date",
        ],
        all_closed,
    )
    _write_csv(
        os.path.join(out_dir, WD.FILES["wc_active_csv"]),
        [
            "facility_id", "firm_id", "region_desk", "snapshot_year", "snapshot_date",
            "sector_code", "committed_limit_sek", "net_drawn_sek",
            "uc_score_z", "equity_ratio_z", "performing_status", "extract_pull_date",
        ],
        all_active,
    )
    _write_csv(
        os.path.join(out_dir, WD.FILES["wc_flows_csv"]),
        [
            "clearing_txn_id", "firm_id", "snapshot_year", "clearing_date",
            "flow_category", "amount_sek", "extract_pull_date",
        ],
        all_flows,
    )
    return {
        "wc_closed_unique": len(closed_rows),
        "wc_closed_raw": len(all_closed),
        "wc_active_unique": len(active_rows),
        "wc_active_raw": len(all_active),
        "wc_flows_unique": len(flow_rows),
        "wc_flows_raw": len(all_flows),
    }


def _write_tl_files(out_dir, w2, rng):
    """Emit Archive 2 term-loan files directly from frozen core.world_tl(SEED)
    with sequential loan IDs assigned in strict alphabetical desk order (JNK..UPP).
    Underlying 256-path counts are 100% byte-identical to Architecture 4.
    """
    paths = core._PATHS

    loan_num = 10012400
    hist_rows = []
    dup_rows = []
    for yr in (2022, 2023, 2024, 2025):
        for reg in ALPHA_REGIONS:
            c256 = w2["hist_counts"][(yr, reg)]
            d256 = w2["hist_defs"][(yr, reg)]
            reg_chunk = []
            for pidx in range(256):
                cnt = int(c256[pidx])
                if cnt == 0:
                    continue
                defs = int(d256[pidx])
                g0, g1, g2, g3 = (GRADE_LABELS[int(x)] for x in paths[pidx])
                for j in range(cnt):
                    reg_chunk.append((g0, g1, g2, g3, 1 if j < defs else 0))
            rng.shuffle(reg_chunk)
            steps = rng.integers(3, 19, size=len(reg_chunk))
            secs = rng.integers(0, len(WD.SME_SECTORS), size=len(reg_chunk))
            princs = np.clip(np.exp(rng.normal(1.62, 0.58, size=len(reg_chunk))), 0.45, 65.0)
            for k, (g0, g1, g2, g3, yv) in enumerate(reg_chunk):
                loan_num += int(steps[k])
                row = [
                    f"LN{loan_num:08d}",
                    yr,
                    _messy_region(reg, rng, p_mess=0.14),
                    WD.SME_SECTORS[int(secs[k])],
                    f"{float(princs[k]):.2f}",
                    g0, g1, g2, g3,
                    yv,
                    "2027-01-05",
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

    loan26_num = 81002500
    rows_26 = []
    dup_26 = []
    for reg in ALPHA_REGIONS:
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
                f"LN{loan26_num:08d}",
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
                dup[9] = "2027-01-07"
                dup[2] = reg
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
    return f"{yr}Q{q}"


def _write_cre_files(out_dir, w3, rng):
    """Emit Archive 3 CRE SPV files directly from frozen core.world_cre(SEED) with
    sequential GRP, NDS, and SPV IDs assigned in strict alphabetical desk order (JNK..UPP).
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

    pg_num = 3011000
    spv_num = 60220000
    sch_num = 90015000
    parent_name_idx = 0

    def process_block_set(d, is_hist):
        nonlocal pg_num, spv_num, sch_num, parent_name_idx
        n_rows = len(d["ltv"])
        assert n_rows % core.CRE_SPVS_PER_PARENT == 0
        n_blocks = n_rows // core.CRE_SPVS_PER_PARENT

        # Group 16-SPV blocks by (snap_yr, reg) and iterate in alphabetical desk order per year
        blocks_by_key = {}
        for bi in range(n_blocks):
            start = bi * core.CRE_SPVS_PER_PARENT
            reg = WD.REGIONS[int(d["reg_idx"][start])]
            snap_yr = int(d["yr"][start]) if is_hist else 2026
            blocks_by_key.setdefault((snap_yr, reg), []).append(start)

        snap_years = (2022, 2023, 2024, 2025) if is_hist else (2026,)
        for snap_yr in snap_years:
            for reg in ALPHA_REGIONS:
                for start in blocks_by_key.get((snap_yr, reg), []):
                    mat_r = d["mat_r"][start]
                    cap_r = float(d["cap_r"][start])

                    part = partitions[int(rng.choice(len(partitions), p=part_probs))]
                    cursor = start
                    for sz in part:
                        pg_num += int(rng.integers(3, 15))
                        pg_id = f"GRP{pg_num:07d}"
                        pg_name = WD.make_parent_name(parent_name_idx, reg, rng)
                        parent_name_idx += 1
                        assets = round(float(rng.uniform(340.0, 1280.0)), 2)
                        liq = round(assets * cap_r, 6)
                        parent_rows.append([
                            pg_id, pg_name, snap_yr, reg,
                            f"{assets:.2f}", f"{liq:.6f}",
                            f"{snap_yr}-12-31",
                        ])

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
                                        f"NDS{sch_num:08d}", pg_id, snap_yr, dq, q_lbl,
                                        inst, f"{amt:.6f}", f"{snap_yr}-12-31",
                                    ])
                            else:
                                inst = "BANK_TERM_AMORTISATION" if (dq % 2 == 1) else "SENIOR_SECURED_FACILITY"
                                sch_num += int(rng.integers(2, 13))
                                mat_rows.append([
                                    f"NDS{sch_num:08d}", pg_id, snap_yr, dq, q_lbl,
                                    inst, f"{tot_m:.6f}", f"{snap_yr}-12-31",
                                ])

                        for j in range(cursor, cursor + sz):
                            spv_num += int(rng.integers(3, 19))
                            ptype = WD.CRE_PROPERTY_TYPES[int(rng.integers(0, len(WD.CRE_PROPERTY_TYPES)))]
                            if is_hist:
                                row = [
                                    f"SPV{spv_num:08d}",
                                    pg_id,
                                    _messy_region(reg, rng, p_mess=0.12),
                                    snap_yr,
                                    ptype,
                                    f"{float(d['ltv'][j]):.6f}",
                                    f"{float(d['dscr'][j]):.6f}",
                                    int(d["own_mat"][j]),
                                    int(d["y"][j]),
                                    "2027-01-07",
                                ]
                                hist_spv_rows.append(row)
                                if rng.random() < 0.008:
                                    dup = list(row)
                                    dup[9] = "2027-01-08"
                                    hist_spv_dups.append(dup)
                            else:
                                book26_spv_rows.append([
                                    f"SPV{spv_num:08d}",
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
    """Unlabelled operational distractors sorted strictly alphabetically by desk (JNK..UPP)."""
    munis = {
        "JNK": ["Eksjo", "Gislaved", "Jonkoping Ostra", "Nassjo", "Tranas", "Varnamo", "Vetlanda"],
        "KRL": ["Arvika", "Karlstad Tingvallastaden", "Kristinehamn", "Saffle", "Sunne"],
        "LNK": ["Atvidaberg", "Finspang", "Linkoping Centrum", "Mjolby", "Motala", "Norrkoping", "Soderkoping"],
        "MLM": ["Angelholm", "Helsingborg", "Kristianstad", "Landskrona", "Lund", "Malmo Stortorget", "Trelleborg", "Ystad"],
        "ORB": ["Hallsberg", "Karlskoga", "Kumla", "Lindesberg", "Orebro Drottninggatan"],
        "UME": ["Lycksele", "Skelleftea", "Umea Vastra", "Vannas"],
        "UPP": ["Balsta", "Enkoping", "Knivsta", "Osthammar", "Tierp", "Uppsala Centrum"],
    }
    b_rows = []
    bid = 4100
    for reg in ALPHA_REGIONS:
        for muni in munis[reg]:
            bid += int(rng.integers(4, 21))
            fte_c = int(rng.integers(7, 29))
            fte_o = int(rng.integers(4, 18))
            sqm = int(rng.integers(240, 1180))
            cost_k = round(sqm * float(rng.uniform(2.15, 3.85)), 1)
            exp_yr = int(rng.integers(2028, 2033))
            exp_q = int(rng.integers(1, 5))
            b_rows.append([
                f"BR{bid:05d}", reg, muni, fte_c, fte_o, sqm,
                f"{cost_k:.1f}", f"{exp_yr}Q{exp_q}", WD.BOOKS_CLOSE,
            ])
    _write_csv(
        os.path.join(out_dir, WD.FILES["dist_branch_csv"]),
        [
            "branch_office_id", "region_code", "municipality", "fte_commercial_staff",
            "fte_operations_staff", "leased_area_sqm", "annual_premises_cost_sekk",
            "lease_expiry_quarter", "report_date",
        ],
        b_rows,
    )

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
        for reg in ALPHA_REGIONS:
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
    for reg in ALPHA_REGIONS:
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
    w1 = core.world_wc(WD.SEED, return_events=True)
    w2 = core.world_tl(WD.SEED)
    w3 = core.world_cre(WD.SEED)

    _write_params_xlsx(out_dir)
    _write_macro_csv(out_dir)
    wc_info = _write_wc_files(out_dir, w1, np.random.default_rng(WD.SEED + 9100))
    tl_info = _write_tl_files(out_dir, w2, np.random.default_rng(WD.SEED + 9200))
    cre_info = _write_cre_files(out_dir, w3, np.random.default_rng(WD.SEED + 9300))
    _write_distractors(out_dir, np.random.default_rng(WD.SEED + 9400))

    review_stats = {}
    h1, b1 = w1["hist"], w1["book27"]
    h3 = w3["hist"]
    for ri, reg in enumerate(WD.REGIONS):
        wc_2425 = 100.0 * float(h1["y"][(h1["reg_idx"] == ri) & (h1["snap_yr"] >= 2024)].mean())
        wc_25 = 100.0 * float(h1["y"][(h1["reg_idx"] == ri) & (h1["snap_yr"] == 2025)].mean())
        tl_2425 = 100.0 * float((w2["hist_defs"][(2024, reg)] + w2["hist_defs"][(2025, reg)]).sum()) / float(
            (w2["hist_counts"][(2024, reg)] + w2["hist_counts"][(2025, reg)]).sum()
        )
        tl_25 = 100.0 * float(w2["hist_defs"][(2025, reg)].sum()) / float(w2["hist_counts"][(2025, reg)].sum())
        cre_2425 = 100.0 * float(h3["y"][(h3["reg_idx"] == ri) & (h3["yr"] >= 2024)].mean())
        cre_25 = 100.0 * float(h3["y"][(h3["reg_idx"] == ri) & (h3["yr"] == 2025)].mean())
        review_stats[reg] = {
            "wc_2025_2026_pd_pct": wc_2425,
            "wc_2026_pd_pct": wc_25,
            "tl_2024_2025_pd_pct": tl_2425,
            "tl_2025_pd_pct": tl_25,
            "cre_2024_2025_pd_pct": cre_2425,
            "cre_2025_pd_pct": cre_25,
            "wc_active_2026": int(np.sum(b1["reg_idx"] == ri)),
            "tl_active_2026": int(w2["c2026"][reg].sum()),
            "cre_active_2026": int(np.sum(w3["book27"]["reg_idx"] == ri)),
        }

    return {
        "wc": wc_info,
        "tl": tl_info,
        "cre": cre_info,
        "review_stats": review_stats,
    }


if __name__ == "__main__":
    res = build_pack()
    print("Pack CSV/XLSX built cleanly:", {k: v for k, v in res.items() if k != "review_stats"})
