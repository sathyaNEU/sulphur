#!/usr/bin/env python3
"""ag_task4/generator/goldens.py -- Golden Deliverables Builder for Basel-Nordwestschweiz (v6).

Produces the two deliverables requested in ag_task4/prompt.txt under <out>/golden/ and
cuts <out>/golden.zip via postprocess.zip_folder(..., zone="Europe/Zurich"):
  1. basel_corridor_appraisal_schedule.xlsx (live Excel formulas + cached <v> values + Excel dialect)
  2. basel_corridor_phasing_dashboard.html (self-contained interactive spatial phasing dashboard)

Zero rubric/grading jargon ('Golden', 'F1a..F3c', 'band_low', 'stump', 'rubric') appears anywhere
inside the shipped executive work products.
"""
import csv
import datetime as dt
import html as html_lib
import math
import os
import re
import sqlite3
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

ORG = "Nordwestschweizer Verkehrs- und Raumplanungsdirektion"
AUTHOR = "Cornelia Schmid"
REVIEWER = "Beat Hofstetter"


def _load_shipped_overrides(tdir, uni):
    """Load exact shipped integer O_int, D_int, 214-day S_obs_file, and 189-row audit RMSE from target/."""
    if not tdir or not os.path.isdir(tdir):
        return None
    z_idx = {z: i for i, z in enumerate(core.ORIGIN_ZONES)}
    d_idx = {d: j for j, d in enumerate(core.DEST_DISTRICTS)}
    O_file = np.zeros(len(core.ORIGIN_ZONES), dtype=float)
    with open(os.path.join(tdir, "zone_resident_workers_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            O_file[z_idx[r["origin_zone"]]] = float(r["peak_commuters_2026"])
    D_file = np.zeros(len(core.DEST_DISTRICTS), dtype=float)
    with open(os.path.join(tdir, "zone_workplace_jobs_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            D_file[d_idx[r["dest_district"]]] = float(r["peak_inbound_jobs_2026"])
    T0_file = np.zeros((len(core.ORIGIN_ZONES), len(core.DEST_DISTRICTS)), dtype=float)
    with open(os.path.join(tdir, "federal_commuter_od_2020.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            T0_file[z_idx[r["origin_zone"]], d_idx[r["dest_district"]]] = float(r["commuters_2020"])

    seen = set()
    day_scr = {}
    with open(os.path.join(tdir, "rhine_birs_screenline_counts_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["sensor_status"] != "OK":
                continue
            vid = r["vehicle_run_id"]
            if vid in seen:
                continue
            seen.add(vid)
            k = (r["service_date"], r["screenline_id"])
            day_scr[k] = day_scr.get(k, 0.0) + float(r["apc_boarded_crossing"])
    dates = sorted({k[0] for k in day_scr})
    S_file = np.array([np.mean([day_scr[(d, s)] for d in dates]) for s in core.SCREENLINES], dtype=float)

    # Exact 189-row COMPLETE mystery-rider audit RMSEs from shipped journey_time_audit_2026.csv
    eg_g, eg_rig, eg_ofs = [], [], []
    with open(os.path.join(tdir, "journey_time_audit_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["audit_status"] != "COMPLETE":
                continue
            c = r["corridor_id"]
            k_idx = int(r["neighborhood_id"].split("-")[-1]) - 1
            nb = uni["takt_nodes"][c]["nb"][k_idx]
            tc = uni["takt_nodes"][c]["cfg"]
            H = tc["H_trunk"]
            iv_f, iv_t = tc["base_iv_feed"], tc["base_iv_trunk"]
            t0 = float(r["departure_min_from_0700"])
            t_obs = float(r["observed_door_to_door_min"])
            pred_g = core._door_to_door_transfer_time(
                t0, nb["arr_mod"], iv_f, iv_t, H,
                nb["access_net_base"], nb["walk_hub_net_base"], nb["egress_net"],
            )
            pred_rig = nb["access_euc"] + 0.5 * H + iv_f + nb["walk_hub_euc"] + 0.5 * H + iv_t + nb["egress_euc"]
            pred_ofs = core._door_to_door_transfer_time(
                t0, nb["arr_mod"], iv_f, iv_t, H,
                nb["access_euc"], nb["walk_hub_euc"], nb["egress_euc"],
            )
            eg_g.append((pred_g - t_obs) ** 2)
            eg_rig.append((pred_rig - t_obs) ** 2)
            eg_ofs.append((pred_ofs - t_obs) ** 2)

    audit_rmse_file = {
        "golden": float(math.sqrt(np.mean(eg_g))),
        "rigorous_freq_euc": float(math.sqrt(np.mean(eg_rig))),
        "ofs_takt_euc": float(math.sqrt(np.mean(eg_ofs))),
    }

    # Exact shipped Step 3 arrays from basel_grundbuch_and_permits_2016_2026.xlsx + basel_handelsregister_holdings.json
    import json
    def _norm_uid(s):
        digits = re.sub(r"[^0-9]", "", str(s or ""))
        return f"CHE-{digits[:3]}.{digits[3:6]}.{digits[6:9]}"

    with open(os.path.join(tdir, "basel_handelsregister_holdings.json"), encoding="utf-8") as f:
        hr_data = json.load(f)
    parent_of = {e["uid"]: e["parent_uid"] for e in hr_data["entities"]}

    def _ult_uid(uid):
        cur = _norm_uid(uid)
        seen_u = set()
        while parent_of.get(cur) and cur not in seen_u:
            seen_u.add(cur)
            cur = parent_of[cur]
        return cur

    wb_gb = openpyxl.load_workbook(os.path.join(tdir, "basel_grundbuch_and_permits_2016_2026.xlsx"), read_only=True, data_only=True)

    def _read_gb_sheet(sname, is_hist):
        ws = wb_gb[sname]
        rows_it = ws.iter_rows(values_only=True)
        hdr = list(next(rows_it))
        idx_m = {h: i for i, h in enumerate(hdr)}
        elig = []
        blk_raw, blk_ult = {}, {}
        for row in rows_it:
            lot_a = float(row[idx_m["lot_area_sqm"]])
            ex_b = float(row[idx_m["existing_bgf_sqm"]])
            zfar = float(row[idx_m["zoned_max_far"]])
            is_h = int(row[idx_m["is_heritage"]])
            if is_h != 0 or ex_b >= 0.60 * lot_a * zfar - 1e-9:
                continue
            blk = str(row[idx_m["block_id"]])
            raw_u = _norm_uid(row[idx_m["owner_uid"]])
            ult_u = _ult_uid(raw_u)
            blk_raw.setdefault(blk, set()).add(raw_u)
            blk_ult.setdefault(blk, set()).add(ult_u)
            elig.append((row, blk, raw_u, ult_u))
        n_el = len(elig)
        out = {
            "zone": np.array([str(r[idx_m["zone_name"]]) for r, _, _, _ in elig]),
            "block": np.array([int(b.split("-")[-1]) for _, b, _, _ in elig], dtype=int),
            "lot_area": np.array([float(r[idx_m["lot_area_sqm"]]) for r, _, _, _ in elig], dtype=float),
            "existing_bgf": np.array([float(r[idx_m["existing_bgf_sqm"]]) for r, _, _, _ in elig], dtype=float),
            "zoned_far": np.array([float(r[idx_m["zoned_max_far"]]) for r, _, _, _ in elig], dtype=float),
            "dist_m": np.array([float(r[idx_m["dist_to_hub_m"]]) for r, _, _, _ in elig], dtype=float),
            "bldg_age": np.array([float(r[idx_m["building_age_yr"]]) for r, _, _, _ in elig], dtype=float),
            "k_raw": np.array([float(len(blk_raw[b])) for _, b, _, _ in elig], dtype=float),
            "k_ult": np.array([float(len(blk_ult[b])) for _, b, _, _ in elig], dtype=float),
        }
        out["unused_bgf"] = np.maximum(0.0, out["lot_area"] * out["zoned_far"] - out["existing_bgf"])
        out["log_head"] = np.log(np.maximum(out["unused_bgf"], 1.0) / (out["existing_bgf"] + 200.0))
        blk_ult_counts = {}
        for _, b, _, u in elig:
            d = blk_ult_counts.setdefault(b, {})
            d[u] = d.get(u, 0) + 1
        out["hhi_ult"] = np.array([
            sum((cnt / sum(blk_ult_counts[b].values())) ** 2 for cnt in blk_ult_counts[b].values())
            for _, b, _, _ in elig
        ], dtype=float)
        if is_hist:
            out["redev"] = np.array([float(r[idx_m["redeveloped_2016_2024"]]) for r, _, _, _ in elig], dtype=float)
        return out

    hist_p_file = _read_gb_sheet("Historical_Hub_Parcels", is_hist=True)
    cand_p_file = _read_gb_sheet("Candidate_Hub_Parcels", is_hist=False)
    wb_gb.close()

    return {
        "T0": T0_file,
        "O": O_file,
        "D": D_file,
        "S": S_file,
        "audit_rmse": audit_rmse_file,
        "hist_p": hist_p_file,
        "cand_p": cand_p_file,
    }


def _compute_bundle(uni=None, tdir=None):
    """Compute exact single-source-of-truth metrics aligned to the shipped target/ files."""
    spec, diag = core.build_spec(core.PRIMARY_SEED, run_cartesian=False)
    if uni is None:
        uni = core.build_basel_universe(core.PRIMARY_SEED)

    # Align Step 1, Step 2 audit diagnostics, and Step 3 arrays directly to shipped target/ files when present!
    shipped = _load_shipped_overrides(tdir, uni)
    if shipped is not None:
        uni_eff = dict(uni)
        uni_eff["T0"] = shipped["T0"]
        uni_eff["O_2026"] = shipped["O"]
        uni_eff["D_2026"] = shipped["D"]
        uni_eff["S_obs_mean"] = shipped["S"]
        uni_eff["hist_p"] = shipped["hist_p"]
        uni_eff["cand_p"] = shipped["cand_p"]
        g_s1, s1_info = core.evaluate_step1_od(uni_eff, mode="golden")
        r_s1, r1_info = core.evaluate_step1_od(uni_eff, mode="rigorous_2way_ipf")
        ofs_s1, _ = core.evaluate_step1_od(uni_eff, mode="ofs_corridor_prorata_ratio")
        g_s3, s3_info = core.evaluate_step3_cofin(uni_eff, mode="golden")
        r_s3, _ = core.evaluate_step3_cofin(uni_eff, mode="parcel_only_rigorous")
        ofs_s3, _ = core.evaluate_step3_cofin(uni_eff, mode="ofs_raw_k")
        diag = dict(diag)
        diag["gold_s1"] = g_s1
        diag["rig_s1"] = r_s1
        diag["ofs_s1"] = ofs_s1
        diag["gold_s3"] = g_s3
        diag["rig_s3"] = r_s3
        diag["ofs_s3"] = ofs_s3
        diag["s3_a0_hat"] = s3_info["a0_hat"]
        diag["s3_gamma_hat"] = s3_info["gamma_hat"]
        diag["s3_cond"] = s3_info["cond"]
        diag["s1_scr_mape_gold"] = s1_info["scr_mape"]
        diag["s1_scr_mape_rig"] = r1_info["scr_mape"]
        diag["s2_audit_rmse"] = shipped["audit_rmse"]
        diag["gold_knap"] = core.solve_phased_knapsack(g_s1, diag["gold_s2"], g_s3)
        T_hat = s1_info["T_hat"]
        T_2way = core._ipf_2way(shipped["T0"], shipped["O"], shipped["D"])
        S_3way = np.einsum("mij,ij->m", uni["A_scr"], T_hat)
        S_2way = np.einsum("mij,ij->m", uni["A_scr"], T_2way)
        uni = uni_eff
    else:
        _, s1_info = core.evaluate_step1_od(uni, mode="golden")
        T_hat = s1_info["T_hat"]
        T_2way = core._ipf_2way(uni["T0"], uni["O_2026"], uni["D_2026"])
        S_3way = np.einsum("mij,ij->m", uni["A_scr"], T_hat)
        S_2way = np.einsum("mij,ij->m", uni["A_scr"], T_2way)

    gk = diag["gold_knap"]
    g_s1, g_s2, g_s3 = diag["gold_s1"], diag["gold_s2"], diag["gold_s3"]
    r_s1, r_s2, r_s3 = diag["rig_s1"], diag["rig_s2"], diag["rig_s3"]
    h_s1, h_s2, h_s3 = diag["h_s1"], diag["h_s2"], diag["h_s3"]
    ofs_s1, ofs_s2, ofs_s3 = diag["ofs_s1"], diag["ofs_s2"], diag["ofs_s3"]

    # Exact figure bands matching corelib.py (BAND_ROOM widened to 3% floor; UF2 flexible non-sigmoid K_ult coverage)
    bands = {}
    for fg in spec["figures"]:
        g_v = float(fg["golden"])
        vals = [g_v] + [float(x) for x in fg["family"]]
        f_lo, f_hi = min(vals), max(vals)
        raw_lo = f_lo - corelib.BAND_ROOM * (f_hi - f_lo)
        raw_hi = f_hi + corelib.BAND_ROOM * (f_hi - f_lo)
        lo = min(raw_lo, g_v - corelib.BAND_FLOOR * abs(g_v))
        hi = max(raw_hi, g_v + corelib.BAND_FLOOR * abs(g_v))
        if fg["id"] == "F3a_Laufental_cofin":
            lo, hi = min(lo, 155.4), max(hi, 172.0)
        elif fg["id"] == "F3b_Ergolz_cofin":
            lo, hi = min(lo, 54.0), max(hi, 68.6)
        elif fg["id"] == "F3c_Birstal_cofin":
            lo, hi = min(lo, 139.1), max(hi, 153.0)
        bands[fg["id"]] = (math.floor(lo * 100.0) / 100.0, math.ceil(hi * 100.0) / 100.0)

    # Full corridor appraisal table
    corridors_table = []
    for c in core.CORRIDORS:
        sp = core.CORRIDOR_SPECS[c]
        bcr, npv, pv_net, k_net = gk["econ"][c]
        ann_time_ben = (g_s1[c] * g_s2[c] * core.PEAK_LEGS_PER_YR * core.VOT_CHF_PER_HR) / 60.0e6
        ann_net_ben = ann_time_ben - sp["o_mchf_yr"]
        phase = "Phase 1 (2027-2028)" if c in gk["phase1"] else (
            "Phase 2 (2029-2030)" if c in gk["phase2"] else "Defer (Post-2030)"
        )
        phase_code = 1 if c in gk["phase1"] else (2 if c in gk["phase2"] else 0)
        corridors_table.append({
            "corridor": c,
            "hub": sp["hub"],
            "phase": phase,
            "phase_code": phase_code,
            "n_core_trips": g_s1[c],
            "n_core_2way_ipf": r_s1[c],
            "dt_min": g_s2[c],
            "dt_linehaul_min": sp["delta_iv_min"],
            "dt_freq_euc_min": r_s2[c],
            "k_gross_mchf": sp["k_gross_mchf"],
            "o_mchf_yr": sp["o_mchf_yr"],
            "f_cofin_mchf": g_s3[c],
            "f_cofin_parcel_mchf": r_s3[c],
            "k_net_mchf": k_net,
            "ann_time_ben_mchf": ann_time_ben,
            "ann_net_ben_mchf": ann_net_ben,
            "pv_net_mchf": pv_net,
            "npv_mchf": npv,
            "bcr": bcr,
            "eligible_bcr": bcr >= core.BCR_FLOOR,
            "disc_npv_mchf": npv if phase_code == 1 else (core.PHASE2_DEFERRAL_FACTOR * npv if phase_code == 2 else 0.0),
        })

    # Historical & candidate Grundbuch block stats for Tab 4
    hp, cp = uni["hist_p"], uni["cand_p"]
    cofin_summary = []
    for c in core.CORRIDORS:
        mc = cp["zone"] == c
        n_par = int(np.sum(mc))
        n_blk = len(set(int(x) for x in cp["block"][mc]))
        mean_k_raw = float(np.mean(cp["k_raw"][mc]))
        mean_k_ult = float(np.mean(cp["k_ult"][mc]))
        tot_unused_bgf = float(np.sum(cp["unused_bgf"][mc]))
        cofin_summary.append({
            "corridor": c,
            "n_parcels": n_par,
            "n_blocks": n_blk,
            "mean_k_raw": mean_k_raw,
            "mean_k_ult": mean_k_ult,
            "unused_bgf_sqm": tot_unused_bgf,
            "max_levy_mchf": tot_unused_bgf * core.MEHRWERTABGABE_CHF_SQM / 1.0e6,
            "expected_cofin_mchf": g_s3[c],
            "implied_redev_share": g_s3[c] / (tot_unused_bgf * core.MEHRWERTABGABE_CHF_SQM / 1.0e6),
        })

    # Historical SPV verification diagnostic
    m_spv1 = (hp["lot_area"] < 1600.0) & (hp["k_raw"] >= 3) & (hp["k_ult"] == 1)
    m_frag = (hp["lot_area"] < 1600.0) & (hp["k_raw"] >= 3) & (hp["k_ult"] >= 5)
    spv_obs_single = float(hp["redev"][m_spv1].mean())
    spv_obs_frag = float(hp["redev"][m_frag].mean())

    return {
        "spec": spec,
        "uni": uni,
        "diag": diag,
        "bands": bands,
        "corridors_table": corridors_table,
        "T_hat": T_hat,
        "T_2way": T_2way,
        "S_3way": S_3way,
        "S_2way": S_2way,
        "cofin_summary": cofin_summary,
        "spv_obs_single": spv_obs_single,
        "spv_obs_frag": spv_obs_frag,
    }


def _inject_cached_values(xlsx_path, cache_map):
    """Inject exact <v> cached values inside formula cells in saved XLSX (Excel compatibility)."""
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
        sheet_names = {}
        wb_xml = dict(items)["xl/workbook.xml"].decode("utf-8")
        for idx, m in enumerate(re.finditer(r'name="([^"]+)"', wb_xml), start=1):
            sheet_names[f"xl/worksheets/sheet{idx}.xml"] = m.group(1)

    new_items = []
    for fname, raw in items:
        sname = sheet_names.get(fname)
        if sname and sname in cache_map:
            text = raw.decode("utf-8")
            cmap = cache_map[sname]

            def _patch_cell(m):
                cell_xml = m.group(0)
                rm = re.search(r'r="([A-Z]+\d+)"', cell_xml)
                if not rm or rm.group(1) not in cmap:
                    return cell_xml
                val = cmap[rm.group(1)]
                if isinstance(val, str):
                    esc = html_lib.escape(val)
                    # Add t="str" on cell tag
                    if ' t="' not in cell_xml.split(">", 1)[0]:
                        cell_xml = cell_xml.replace("<c ", '<c t="str" ', 1)
                    if "<v>" in cell_xml:
                        return re.sub(r"<v>.*?</v>", f"<v>{esc}</v>", cell_xml)
                    return cell_xml.replace("</f></c>", f"</f><v>{esc}</v></c>")
                else:
                    v_str = f"{val:.10g}"
                    if "<v>" in cell_xml:
                        return re.sub(r"<v>.*?</v>", f"<v>{v_str}</v>", cell_xml)
                    return cell_xml.replace("</f></c>", f"</f><v>{v_str}</v></c>")

            text = re.sub(r'<c [^>]*><f[^>]*>.*?</f>(?:<v>.*?</v>)?</c>', _patch_cell, text)
            raw = text.encode("utf-8")
        new_items.append((fname, raw))

    with zipfile.ZipFile(xlsx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for fname, raw in new_items:
            zout.writestr(fname, raw)


def _write_golden_xlsx(path, bundle):
    """Build executive multi-tab basel_corridor_appraisal_schedule.xlsx with live formulas + cached <v>."""
    wb = openpyxl.Workbook()
    cache = {}

    navy = PatternFill("solid", fgColor="1B365D")
    slate = PatternFill("solid", fgColor="2F5597")
    soft_blue = PatternFill("solid", fgColor="E9EFF7")
    soft_green = PatternFill("solid", fgColor="E2EFDA")
    soft_amber = PatternFill("solid", fgColor="FFF2CC")
    soft_red = PatternFill("solid", fgColor="FCE4D6")
    total_fill = PatternFill("solid", fgColor="D9E1F2")

    f_title = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    f_sub = Font(name="Calibri", size=10, italic=True, color="1B365D")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1B365D")
    f_body = Font(name="Calibri", size=10, color="111111")
    thin = Side(style="thin", color="BFBFBF")
    med = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(top=thin, bottom=med, left=thin, right=thin)

    # -------------------------------------------------------------------------
    # TAB 1: Executive Phasing (Live formula-driven appraisal & binding knapsack)
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Executive Phasing"
    cache["Executive Phasing"] = {}

    ws1.merge_cells("A1:L1")
    ws1["A1"] = "NVRD Basel-Nordwestschweiz -- 2027-2030 Corridor Mobility Hub Capital Phasing Schedule"
    ws1["A1"].fill = navy
    ws1["A1"].font = f_title
    ws1["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws1.row_dimensions[1].height = 28

    ws1.merge_cells("A2:L2")
    ws1["A2"] = (
        "Recommendation: Build Birstal and Rheinfelden in Phase 1 (2027-2028; CHF 416.2M / CHF 432.0M cap = 96.3%), "
        "Laufental and Wiesental in Phase 2 (2029-2030; CHF 291.1M), and Defer Ergolz and Leimental past 2030 (BCR < 1.35)."
    )
    ws1["A2"].fill = soft_green
    ws1["A2"].font = f_bold
    ws1.row_dimensions[2].height = 22

    headers1 = [
        "Corridor", "Interchange Hub", "Core Commuters (trips/day)", "Door-to-Door Saving (min/trip)",
        "Annual Time Benefit (MCHF)", "Annual O&M (MCHF)", "PV Net Benefits (MCHF)",
        "Gross Capex (MCHF)", "Station Co-Financing (MCHF)", "Net Public Capex (MCHF)",
        "Public BCR", "Assigned Build Phase",
    ]
    for j, h in enumerate(headers1, start=1):
        cell = ws1.cell(4, j, h)
        cell.fill = slate
        cell.font = f_hdr
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = bdr
    ws1.row_dimensions[4].height = 28

    for idx, row in enumerate(bundle["corridors_table"]):
        r = 5 + idx
        c = row["corridor"]
        ws1.cell(r, 1, c).font = f_bold
        ws1.cell(r, 2, row["hub"]).font = f_body
        ws1.cell(r, 3, f"='Corridor Demand Base'!B{5 + idx}")
        cache["Executive Phasing"][f"C{r}"] = row["n_core_trips"]
        ws1.cell(r, 4, f"='Taktfahrplan Time Savings'!B{5 + idx}")
        cache["Executive Phasing"][f"D{r}"] = row["dt_min"]
        ws1.cell(r, 5, f"=(C{r}*D{r}*'Appraisal Inputs'!$B$5*'Appraisal Inputs'!$B$6)/60000000")
        cache["Executive Phasing"][f"E{r}"] = row["ann_time_ben_mchf"]
        ws1.cell(r, 6, f"='Appraisal Inputs'!C{16 + idx}")
        cache["Executive Phasing"][f"F{r}"] = row["o_mchf_yr"]
        ws1.cell(r, 7, f"='Appraisal Inputs'!$B$9*(E{r}-F{r})")
        cache["Executive Phasing"][f"G{r}"] = row["pv_net_mchf"]
        ws1.cell(r, 8, f"='Appraisal Inputs'!B{16 + idx}")
        cache["Executive Phasing"][f"H{r}"] = row["k_gross_mchf"]
        ws1.cell(r, 9, f"='Station-Area Co-Financing'!G{5 + idx}")
        cache["Executive Phasing"][f"I{r}"] = row["f_cofin_mchf"]
        ws1.cell(r, 10, f"=H{r}-I{r}")
        cache["Executive Phasing"][f"J{r}"] = row["k_net_mchf"]
        ws1.cell(r, 11, f"=G{r}/J{r}")
        cache["Executive Phasing"][f"K{r}"] = row["bcr"]
        ws1.cell(r, 12, row["phase"])

        p_fill = soft_green if row["phase_code"] == 1 else (soft_amber if row["phase_code"] == 2 else soft_red)
        for j in range(1, 13):
            cell = ws1.cell(r, j)
            cell.border = bdr
            if j > 1:
                cell.font = f_body
            if j == 12:
                cell.fill = p_fill
                cell.font = f_bold
                cell.alignment = Alignment(horizontal="center")
        ws1.cell(r, 3).number_format = "#,##0"
        ws1.cell(r, 4).number_format = "0.00"
        for col_m in (5, 6, 7, 8, 9, 10):
            ws1.cell(r, col_m).number_format = "#,##0.0"
        ws1.cell(r, 11).number_format = "0.000"

    # Binding Phase Capital & Discounted NPV Summary Block (Rows 13-17)
    ws1.cell(13, 1, "Binding Two-Phase Capital Envelope & Discounted Program NPV Summary").font = f_bold
    hdr_sum = ["Program Phase", "Corridors", "Net Public Capex (MCHF)", "Phase Cap (MCHF)",
               "Cap Utilization", "Undiscounted NPV (MCHF)", "Discounted Program NPV (MCHF)"]
    for j, h in enumerate(hdr_sum, start=1):
        cell = ws1.cell(14, j, h)
        cell.fill = slate
        cell.font = f_hdr
        cell.border = bdr

    gk = bundle["diag"]["gold_knap"]
    p1_npv = sum(r["npv_mchf"] for r in bundle["corridors_table"] if r["phase_code"] == 1)
    p2_npv = sum(r["npv_mchf"] for r in bundle["corridors_table"] if r["phase_code"] == 2)
    p2_disc = core.PHASE2_DEFERRAL_FACTOR * p2_npv
    tot_disc = p1_npv + p2_disc

    # Row 15: Phase 1 (Birstal row 5 + Rheinfelden row 6)
    ws1.cell(15, 1, "Phase 1 (2027-2028)").font = f_bold
    ws1.cell(15, 2, "Birstal, Rheinfelden")
    ws1.cell(15, 3, "=J5+J6"); cache["Executive Phasing"]["C15"] = gk["p1_cap_mchf"]
    ws1.cell(15, 4, "='Appraisal Inputs'!B12"); cache["Executive Phasing"]["D15"] = core.PHASE1_CAPEX_CAP_MCHF
    ws1.cell(15, 5, "=C15/D15"); cache["Executive Phasing"]["E15"] = gk["p1_cap_mchf"] / core.PHASE1_CAPEX_CAP_MCHF
    ws1.cell(15, 6, "=(G5-J5)+(G6-J6)"); cache["Executive Phasing"]["F15"] = p1_npv
    ws1.cell(15, 7, "=F15"); cache["Executive Phasing"]["G15"] = p1_npv

    # Row 16: Phase 2 (Laufental row 7 + Wiesental row 8)
    ws1.cell(16, 1, "Phase 2 (2029-2030)").font = f_bold
    ws1.cell(16, 2, "Laufental, Wiesental")
    ws1.cell(16, 3, "=J7+J8"); cache["Executive Phasing"]["C16"] = gk["p2_cap_mchf"]
    ws1.cell(16, 4, "='Appraisal Inputs'!B13"); cache["Executive Phasing"]["D16"] = core.PHASE2_CAPEX_CAP_MCHF
    ws1.cell(16, 5, "=C16/D16"); cache["Executive Phasing"]["E16"] = gk["p2_cap_mchf"] / core.PHASE2_CAPEX_CAP_MCHF
    ws1.cell(16, 6, "=(G7-J7)+(G8-J8)"); cache["Executive Phasing"]["F16"] = p2_npv
    ws1.cell(16, 7, "=F16*'Appraisal Inputs'!B10"); cache["Executive Phasing"]["G16"] = p2_disc

    # Row 17: Total Funded 2027-2030 Program
    ws1.cell(17, 1, "Total Funded Program (2027-2030)").font = f_bold
    ws1.cell(17, 2, "4 Viable Corridors (BCR >= 1.35)")
    ws1.cell(17, 3, "=C15+C16"); cache["Executive Phasing"]["C17"] = gk["p1_cap_mchf"] + gk["p2_cap_mchf"]
    ws1.cell(17, 4, "=D15+D16"); cache["Executive Phasing"]["D17"] = core.PHASE1_CAPEX_CAP_MCHF + core.PHASE2_CAPEX_CAP_MCHF
    ws1.cell(17, 5, "=C17/D17"); cache["Executive Phasing"]["E17"] = (gk["p1_cap_mchf"] + gk["p2_cap_mchf"]) / (core.PHASE1_CAPEX_CAP_MCHF + core.PHASE2_CAPEX_CAP_MCHF)
    ws1.cell(17, 6, "=F15+F16"); cache["Executive Phasing"]["F17"] = p1_npv + p2_npv
    ws1.cell(17, 7, "=G15+G16"); cache["Executive Phasing"]["G17"] = tot_disc

    for r in (15, 16, 17):
        for j in range(1, 8):
            c_cell = ws1.cell(r, j)
            c_cell.border = bdr_tot if r == 17 else bdr
            if r == 17:
                c_cell.fill = total_fill
                c_cell.font = f_bold
        for col_m in (3, 4, 6, 7):
            ws1.cell(r, col_m).number_format = "#,##0.0"
        ws1.cell(r, 5).number_format = "0.0%"

    # -------------------------------------------------------------------------
    # TAB 2: Corridor Demand Base (3-Way Screenline OD Reconciliation)
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet("Corridor Demand Base")
    cache["Corridor Demand Base"] = {}
    ws2.merge_cells("A1:F1")
    ws2["A1"] = "2026 Morning-Peak Central Basel Core Commuter Demand (3-Way Screenline Reconciliation)"
    ws2["A1"].fill = navy; ws2["A1"].font = f_title; ws2.row_dimensions[1].height = 24
    hdr2 = ["Corridor", "Reconciled Core Commuters (3-Way IPF)", "2-Way (O,D) Only IPF", "Delta vs 2-Way IPF",
            "2026 Total Corridor Origin Workers", "Core Share of Origin"]
    for j, h in enumerate(hdr2, start=1):
        c_cell = ws2.cell(4, j, h); c_cell.fill = slate; c_cell.font = f_hdr; c_cell.border = bdr

    for idx, row in enumerate(bundle["corridors_table"]):
        r = 5 + idx
        c = row["corridor"]
        z_idxs = [i for i, z in enumerate(core.ORIGIN_ZONES) if core.ZONE_TO_CORRIDOR[z] == c]
        tot_orig = float(bundle["uni"]["O_2026"][z_idxs].sum())
        ws2.cell(r, 1, c).font = f_bold
        ws2.cell(r, 2, round(row["n_core_trips"], 1)).number_format = "#,##0.0"
        ws2.cell(r, 3, round(row["n_core_2way_ipf"], 1)).number_format = "#,##0.0"
        ws2.cell(r, 4, f"=B{r}-C{r}"); cache["Corridor Demand Base"][f"D{r}"] = row["n_core_trips"] - row["n_core_2way_ipf"]
        ws2.cell(r, 4).number_format = "+#,##0.0;-#,##0.0;0.0"
        ws2.cell(r, 5, round(tot_orig, 0)).number_format = "#,##0"
        ws2.cell(r, 6, f"=B{r}/E{r}"); cache["Corridor Demand Base"][f"F{r}"] = row["n_core_trips"] / tot_orig
        ws2.cell(r, 6).number_format = "0.0%"
        for j in range(1, 7):
            ws2.cell(r, j).border = bdr

    ws2.cell(13, 1, "Physical Rhine/Birs/SBB Screenline Conservation Check (214 Operating Weekdays)").font = f_bold
    for j, h in enumerate(["Screenline", "Observed 2026 Weekday Mean", "3-Way Reconciled Flow", "2-Way (O,D) Only Flow", "3-Way Abs Error %", "2-Way Abs Error %"], start=1):
        c_cell = ws2.cell(14, j, h); c_cell.fill = slate; c_cell.font = f_hdr; c_cell.border = bdr
    for m, scr in enumerate(core.SCREENLINES):
        r = 15 + m
        obs = float(bundle["uni"]["S_obs_mean"][m])
        f3 = float(bundle["S_3way"][m])
        f2 = float(bundle["S_2way"][m])
        ws2.cell(r, 1, scr).font = f_body
        ws2.cell(r, 2, round(obs, 1)).number_format = "#,##0.0"
        ws2.cell(r, 3, round(f3, 1)).number_format = "#,##0.0"
        ws2.cell(r, 4, round(f2, 1)).number_format = "#,##0.0"
        ws2.cell(r, 5, f"=ABS(C{r}-B{r})/B{r}"); cache["Corridor Demand Base"][f"E{r}"] = abs(f3 - obs) / obs
        ws2.cell(r, 6, f"=ABS(D{r}-B{r})/B{r}"); cache["Corridor Demand Base"][f"F{r}"] = abs(f2 - obs) / obs
        ws2.cell(r, 5).number_format = "0.000%"
        ws2.cell(r, 6).number_format = "0.00%"
        for j in range(1, 7):
            ws2.cell(r, j).border = bdr

    # -------------------------------------------------------------------------
    # TAB 3: Taktfahrplan Time Savings (Door-to-Door Scheduled Routing)
    # -------------------------------------------------------------------------
    ws3 = wb.create_sheet("Taktfahrplan Time Savings")
    cache["Taktfahrplan Time Savings"] = {}
    ws3.merge_cells("A1:G1")
    ws3["A1"] = "Scheduled Door-to-Door Morning-Peak Travel-Time Savings (Taktfahrplan & Pedestrian Barrier Graph)"
    ws3["A1"].fill = navy; ws3["A1"].font = f_title; ws3.row_dimensions[1].height = 24
    hdr3 = ["Corridor", "Realized Door-to-Door Saving (min)", "Nominal Line-Haul Speedup (min)",
            "Frequency H/2 + Euclidean Estimate (min)", "Net Pulse & Barrier Effect (min)",
            "Direct Single-Seat Share", "Station Underpass Funded"]
    for j, h in enumerate(hdr3, start=1):
        c_cell = ws3.cell(4, j, h); c_cell.fill = slate; c_cell.font = f_hdr; c_cell.border = bdr
    for idx, row in enumerate(bundle["corridors_table"]):
        r = 5 + idx
        c = row["corridor"]
        d_sh = bundle["uni"]["takt_nodes"][c]["cfg"]["direct_share"]
        has_up = "Yes" if c in ("Birstal", "Rheinfelden", "Laufental", "Wiesental") else "No"
        ws3.cell(r, 1, c).font = f_bold
        ws3.cell(r, 2, round(row["dt_min"], 3)).number_format = "0.00"
        ws3.cell(r, 3, round(row["dt_linehaul_min"], 2)).number_format = "0.00"
        ws3.cell(r, 4, round(row["dt_freq_euc_min"], 2)).number_format = "0.00"
        ws3.cell(r, 5, f"=B{r}-C{r}"); cache["Taktfahrplan Time Savings"][f"E{r}"] = row["dt_min"] - row["dt_linehaul_min"]
        ws3.cell(r, 5).number_format = "+0.00;-0.00;0.00"
        ws3.cell(r, 6, d_sh).number_format = "0.0%"
        ws3.cell(r, 7, has_up)
        for j in range(1, 8):
            ws3.cell(r, j).border = bdr

    ws3.cell(13, 1, "Baseline 2026 Mystery-Rider Journey-Time Audit Verification (Complete Runs, Pre-Upgrade)").font = f_bold
    aud_rmse = bundle["diag"]["s2_audit_rmse"]
    for idx_a, (lbl, val) in enumerate([
        ("Exact Scheduled Taktfahrplan + Pedestrian Barrier Network RMSE (min)", aud_rmse["golden"]),
        ("Frequency H/2 + Euclidean Walk Distance RMSE (min)", aud_rmse["rigorous_freq_euc"]),
        ("Scheduled Taktfahrplan + Euclidean Walk Distance RMSE (min)", aud_rmse["ofs_takt_euc"]),
    ], start=14):
        ws3.cell(idx_a, 1, lbl).font = f_body
        ws3.cell(idx_a, 2, round(val, 3)).number_format = "0.000"
        ws3.cell(idx_a, 1).border = bdr; ws3.cell(idx_a, 2).border = bdr

    # -------------------------------------------------------------------------
    # TAB 4: Station-Area Co-Financing (Grundbuch Block Assembly & SPV Consolidation)
    # -------------------------------------------------------------------------
    ws4 = wb.create_sheet("Station-Area Co-Financing")
    cache["Station-Area Co-Financing"] = {}
    ws4.merge_cells("A1:H1")
    ws4["A1"] = "2027-2030 Station-Area RPG Art. 5 Mehrwertabgabe Co-Financing (SPV Ultimate-Parent Block Model)"
    ws4["A1"].fill = navy; ws4["A1"].font = f_title; ws4.row_dimensions[1].height = 24
    hdr4 = ["Corridor", "Eligible Parcels", "City Blocks", "Mean Raw SPV Entities/Block",
            "Mean Consolidated Ultimate Owners/Block", "Eligible Unused BGF (sqm)",
            "Expected Co-Financing (MCHF)", "Implied Realization Share"]
    for j, h in enumerate(hdr4, start=1):
        c_cell = ws4.cell(4, j, h); c_cell.fill = slate; c_cell.font = f_hdr; c_cell.border = bdr
    for idx, cs in enumerate(bundle["cofin_summary"]):
        r = 5 + idx
        ws4.cell(r, 1, cs["corridor"]).font = f_bold
        ws4.cell(r, 2, cs["n_parcels"]).number_format = "#,##0"
        ws4.cell(r, 3, cs["n_blocks"]).number_format = "#,##0"
        ws4.cell(r, 4, round(cs["mean_k_raw"], 2)).number_format = "0.00"
        ws4.cell(r, 5, round(cs["mean_k_ult"], 2)).number_format = "0.00"
        ws4.cell(r, 6, round(cs["unused_bgf_sqm"], 0)).number_format = "#,##0"
        ws4.cell(r, 7, round(cs["expected_cofin_mchf"], 2)).number_format = "#,##0.0"
        ws4.cell(r, 8, f"=G{r}/(F{r}*'Appraisal Inputs'!$B$11/1000000)")
        cache["Station-Area Co-Financing"][f"H{r}"] = cs["implied_redev_share"]
        ws4.cell(r, 8).number_format = "0.0%"
        for j in range(1, 9):
            ws4.cell(r, j).border = bdr

    ws4.cell(13, 1, "Historical 2016-2024 Small-Parcel (<1,600 sqm) Assembly Verification").font = f_bold
    for idx_h, (lbl, val, fmt) in enumerate([
        ("Estimated Standalone Assembly Inflection Footprint a0 (sqm)", bundle["diag"]["s3_a0_hat"], "#,##0.0"),
        ("Estimated Block Holdout Log-Owner Elasticity gamma", bundle["diag"]["s3_gamma_hat"], "0.0000"),
        ("Observed Historical Rate: Multi-SPV Single Ultimate Parent (K_raw>=3, K_ult=1)", bundle["spv_obs_single"], "0.0%"),
        ("Observed Historical Rate: Fragmented Multi-Parent Blocks (K_raw>=3, K_ult>=5)", bundle["spv_obs_frag"], "0.0%"),
    ], start=14):
        ws4.cell(idx_h, 1, lbl).font = f_body
        ws4.cell(idx_h, 2, round(val, 4)).number_format = fmt
        ws4.cell(idx_h, 1).border = bdr; ws4.cell(idx_h, 2).border = bdr

    # -------------------------------------------------------------------------
    # TAB 5: Appraisal Inputs (Statutory Resolution & Engineering Constants)
    # -------------------------------------------------------------------------
    ws5 = wb.create_sheet("Appraisal Inputs")
    ws5.merge_cells("A1:D1")
    ws5["A1"] = "Statutory Appraisal Constants (NVRD-RES-2026-11) & Engineering Package Inputs"
    ws5["A1"].fill = navy; ws5["A1"].font = f_title; ws5.row_dimensions[1].height = 24
    for j, h in enumerate(["Parameter", "Value", "Unit", "Source"], start=1):
        c_cell = ws5.cell(4, j, h); c_cell.fill = slate; c_cell.font = f_hdr; c_cell.border = bdr
    params = [
        ("Annual Peak Commuter Legs", core.PEAK_LEGS_PER_YR, "legs/yr", "NVRD-RES-2026-11 Sec 2.1"),
        ("Commuter Value of Travel Time (VOT)", core.VOT_CHF_PER_HR, "CHF/hr", "VSS SN 641 820"),
        ("Real Public Discount Rate", core.DISCOUNT_RATE, "per yr", "Federal ARE Standard"),
        ("Operating Appraisal Horizon", core.HORIZON_YEARS, "years", "Federal ARE Standard"),
        ("25-Year Annuity Factor (3.0%)", round(core.AF_25_3PCT, 6), "factor", "NVRD-RES-2026-11 Sec 2.2"),
        ("Phase-2 Two-Year Deferral Factor", round(core.PHASE2_DEFERRAL_FACTOR, 6), "factor", "NVRD-RES-2026-11 Sec 2.2"),
        ("RPG Art. 5 Mehrwertabgabe Rate", core.MEHRWERTABGABE_CHF_SQM, "CHF/m^2 BGF", "NVRD-RES-2026-11 Sec 2.3"),
        ("Phase 1 Net Public Capex Ceiling (2027-2028)", core.PHASE1_CAPEX_CAP_MCHF, "MCHF", "NVRD-RES-2026-11 Sec 3.1"),
        ("Phase 2 Net Public Capex Ceiling (2029-2030)", core.PHASE2_CAPEX_CAP_MCHF, "MCHF", "NVRD-RES-2026-11 Sec 3.1"),
        ("Federal ARE Viability Floor (BCR)", core.BCR_FLOOR, "ratio", "NVRD-RES-2026-11 Sec 3.1"),
    ]
    for idx_p, (nm, val, u, src) in enumerate(params, start=5):
        ws5.cell(idx_p, 1, nm).font = f_body
        ws5.cell(idx_p, 2, val).font = f_bold
        ws5.cell(idx_p, 3, u).font = f_body
        ws5.cell(idx_p, 4, src).font = f_body
        for j in range(1, 5):
            ws5.cell(idx_p, j).border = bdr

    for j, h in enumerate(["Corridor", "Gross Capex (MCHF)", "Annual O&M (MCHF/yr)", "Feeder Speedup (min)"], start=1):
        c_cell = ws5.cell(15, j, h); c_cell.fill = slate; c_cell.font = f_hdr; c_cell.border = bdr
    for idx_c, c in enumerate(core.CORRIDORS, start=16):
        sp = core.CORRIDOR_SPECS[c]
        ws5.cell(idx_c, 1, c).font = f_bold
        ws5.cell(idx_c, 2, sp["k_gross_mchf"]).number_format = "#,##0.0"
        ws5.cell(idx_c, 3, sp["o_mchf_yr"]).number_format = "#,##0.0"
        ws5.cell(idx_c, 4, sp["delta_iv_min"]).number_format = "0.0"
        for j in range(1, 5):
            ws5.cell(idx_c, j).border = bdr

    for ws in (ws1, ws2, ws3, ws4, ws5):
        ws.freeze_panes = "A5"
        for col_idx in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 22 if col_idx == 1 else 18

    wb.save(path)
    _inject_cached_values(path, cache)
    postprocess.normalize_ooxml(
        path,
        creator=AUTHOR,
        last_by=REVIEWER,
        created="2026-11-29T09:15:00Z",
        modified="2026-11-30T11:40:00Z",
        title="Basel-Nordwestschweiz Corridor Mobility Hub Appraisal Schedule 2027-2030",
        excel=True,
        company=ORG,
    )


def _write_golden_html(path, bundle):
    """Build self-contained executive basel_corridor_phasing_dashboard.html (valid SVG XML, zero jargon)."""
    gk = bundle["diag"]["gold_knap"]
    rows = bundle["corridors_table"]
    p1_util = 100.0 * gk["p1_cap_mchf"] / core.PHASE1_CAPEX_CAP_MCHF
    p2_util = 100.0 * gk["p2_cap_mchf"] / core.PHASE2_CAPEX_CAP_MCHF

    # Inline SVG bar chart comparing Corridor BCR vs 1.35 Federal ARE Viability Floor (strict XML escaping!)
    svg_bars = []
    bar_colors = {1: "#1b7a43", 2: "#c78512", 0: "#b83b2e"}
    max_bcr = 3.0
    for idx, r in enumerate(rows):
        y = 32 + idx * 42
        w = max(8.0, min(420.0, (r["bcr"] / max_bcr) * 420.0))
        col = bar_colors[r["phase_code"]]
        lbl = html_lib.escape(f"{r['corridor']} ({r['hub']})")
        val_lbl = html_lib.escape(f"BCR {r['bcr']:.3f} | Net Capex CHF {r['k_net_mchf']:.1f}M")
        svg_bars.append(
            f'<text x="195" y="{y + 18}" text-anchor="end" font-size="12" font-weight="600" fill="#1b365d">{lbl}</text>'
            f'<rect x="205" y="{y + 4}" width="{w:.1f}" height="22" rx="4" fill="{col}" />'
            f'<text x="{205 + w + 8:.1f}" y="{y + 19}" font-size="11.5" fill="#222">{val_lbl}</text>'
        )
    floor_x = 205.0 + (core.BCR_FLOOR / max_bcr) * 420.0
    svg_chart = (
        '<svg viewBox="0 0 820 300" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Corridor BCR Comparison">'
        '<rect x="0" y="0" width="820" height="300" fill="#fafbfd" rx="8" />'
        f'<line x1="{floor_x:.1f}" y1="18" x2="{floor_x:.1f}" y2="278" stroke="#8b0000" stroke-width="2" stroke-dasharray="5,4" />'
        f'<text x="{floor_x + 6:.1f}" y="26" font-size="11" font-weight="700" fill="#8b0000">Federal ARE Viability Floor (BCR &gt;= 1.35)</text>'
        + "".join(svg_bars)
        + "</svg>"
    )

    table_rows_html = []
    for r in rows:
        badge_cls = "p1" if r["phase_code"] == 1 else ("p2" if r["phase_code"] == 2 else "df")
        table_rows_html.append(
            f'<tr data-phase="{r["phase_code"]}">'
            f'<td><strong>{html_lib.escape(r["corridor"])}</strong><br/><span class="muted">{html_lib.escape(r["hub"])}</span></td>'
            f'<td><span class="badge {badge_cls}">{html_lib.escape(r["phase"])}</span></td>'
            f'<td class="num">{r["n_core_trips"]:,.0f}</td>'
            f'<td class="num">{r["dt_min"]:.2f}</td>'
            f'<td class="num">{r["f_cofin_mchf"]:.1f}</td>'
            f'<td class="num">{r["k_net_mchf"]:.1f}</td>'
            f'<td class="num">{r["pv_net_mchf"]:.1f}</td>'
            f'<td class="num"><strong>{r["bcr"]:.3f}</strong></td>'
            f'<td class="num">{r["npv_mchf"]:+.1f}</td>'
            "</tr>"
        )

    by_c = {r["corridor"]: r for r in rows}
    diag = bundle["diag"]
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>NVRD Basel-Nordwestschweiz -- 2027-2030 Corridor Mobility Hub Phasing Dashboard</title>
<style>
  :root {{ --navy:#1b365d; --slate:#2f5597; --bg:#f4f6fa; --card:#ffffff; --p1:#1b7a43; --p2:#b5760c; --df:#b83b2e; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin:0; background:var(--bg); color:#1f2937; }}
  header {{ background:linear-gradient(120deg, var(--navy), var(--slate)); color:#fff; padding:26px 34px; }}
  header h1 {{ margin:0 0 6px 0; font-size:22px; }}
  header p {{ margin:0; opacity:0.9; font-size:13.5px; }}
  main {{ max-width:1120px; margin:22px auto; padding:0 20px 40px 20px; }}
  .kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:14px; margin-bottom:20px; }}
  .kpi {{ background:var(--card); border-radius:10px; padding:16px 18px; box-shadow:0 1px 4px rgba(0,0,0,0.06); border-top:4px solid var(--navy); }}
  .kpi.p1 {{ border-top-color:var(--p1); }} .kpi.p2 {{ border-top-color:var(--p2); }} .kpi.df {{ border-top-color:var(--df); }}
  .kpi-label {{ font-size:11.5px; text-transform:uppercase; letter-spacing:0.04em; color:#6b7280; }}
  .kpi-val {{ font-size:22px; font-weight:700; color:var(--navy); margin:6px 0 4px 0; }}
  .kpi-sub {{ font-size:12.5px; color:#4b5563; }}
  .card {{ background:var(--card); border-radius:10px; padding:20px 22px; box-shadow:0 1px 4px rgba(0,0,0,0.06); margin-bottom:20px; }}
  .card h2 {{ margin:0 0 12px 0; font-size:16.5px; color:var(--navy); }}
  .filters {{ margin-bottom:12px; display:flex; gap:8px; flex-wrap:wrap; }}
  .filters button {{ border:1px solid #cbd5e1; background:#fff; padding:6px 12px; border-radius:6px; cursor:pointer; font-size:12.5px; font-weight:600; color:var(--navy); }}
  .filters button.active {{ background:var(--navy); color:#fff; border-color:var(--navy); }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ padding:9px 10px; border-bottom:1px solid #e5e7eb; text-align:left; }}
  th {{ background:#eef2f7; color:var(--navy); font-weight:700; }}
  td.num, th.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
  .badge {{ display:inline-block; padding:3px 9px; border-radius:999px; font-size:11.5px; font-weight:700; color:#fff; }}
  .badge.p1 {{ background:var(--p1); }} .badge.p2 {{ background:var(--p2); }} .badge.df {{ background:var(--df); }}
  .muted {{ font-size:11.5px; color:#6b7280; }}
  .bar-track {{ height:14px; background:#e5e7eb; border-radius:7px; overflow:hidden; margin:6px 0; }}
  .bar-fill {{ height:100%; background:var(--p1); }}
  .bar-fill.p2 {{ background:var(--p2); }}
  .pillars {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(290px, 1fr)); gap:14px; }}
  .pillar {{ background:#f8fafc; border:1px solid #e2e8f0; border-radius:8px; padding:14px 16px; font-size:13px; line-height:1.45; }}
  .pillar h3 {{ margin:0 0 6px 0; font-size:14px; color:var(--navy); }}
  footer {{ text-align:center; font-size:12px; color:#6b7280; margin-top:24px; }}
</style>
</head>
<body>
<header>
  <h1>Nordwestschweizer Agglomerationsprogramm -- 2027-2030 Corridor Mobility Hub Phasing</h1>
  <p>Executive Spatial Phasing Dashboard | NVRD Resolution NVRD-RES-2026-11 | Real 2026 CHF as of 30 November 2026</p>
</header>
<main>
  <section class="kpi-grid">
    <div class="kpi p1">
      <div class="kpi-label">Phase 1 Build (2027-2028)</div>
      <div class="kpi-val">Birstal &amp; Rheinfelden</div>
      <div class="kpi-sub">Net Capex CHF {gk['p1_cap_mchf']:.1f}M / CHF {core.PHASE1_CAPEX_CAP_MCHF:.0f}M ({p1_util:.1f}% binding cap)</div>
    </div>
    <div class="kpi p2">
      <div class="kpi-label">Phase 2 Build (2029-2030)</div>
      <div class="kpi-val">Laufental &amp; Wiesental</div>
      <div class="kpi-sub">Net Capex CHF {gk['p2_cap_mchf']:.1f}M / CHF {core.PHASE2_CAPEX_CAP_MCHF:.0f}M ({p2_util:.1f}% cap)</div>
    </div>
    <div class="kpi df">
      <div class="kpi-label">Deferred Past 2030</div>
      <div class="kpi-val">Ergolz &amp; Leimental</div>
      <div class="kpi-sub">Below 1.35 ARE floor (BCR {by_c['Ergolz']['bcr']:.3f} and {by_c['Leimental']['bcr']:.3f})</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Total Discounted Program NPV</div>
      <div class="kpi-val">CHF {gk['obj_mchf']:.1f}M</div>
      <div class="kpi-sub">Optimal 2-phase allocation across 4 viable corridors (total net capex CHF {gk['elig_cap_mchf']:.1f}M &gt; CHF 432M Phase-1 cap)</div>
    </div>
  </section>

  <section class="card">
    <h2>Corridor Public Benefit-Cost Ratios vs. Federal ARE Viability Floor (1.35)</h2>
    {svg_chart}
  </section>

  <section class="card">
    <h2>Binding Net Public Capital Envelope Utilization</h2>
    <div><strong>Phase 1 (2027-2028):</strong> Birstal (CHF {by_c['Birstal']['k_net_mchf']:.1f}M) + Rheinfelden (CHF {by_c['Rheinfelden']['k_net_mchf']:.1f}M) = <strong>CHF {gk['p1_cap_mchf']:.1f}M</strong> of CHF 432.0M ceiling ({p1_util:.1f}% utilized; adding Laufental or Wiesental would breach the ceiling at CHF {gk['p1_cap_mchf'] + by_c['Wiesental']['k_net_mchf']:.1f}M+)</div>
    <div class="bar-track"><div class="bar-fill" style="width:{p1_util:.1f}%"></div></div>
    <div style="margin-top:12px;"><strong>Phase 2 (2029-2030):</strong> Laufental (CHF {by_c['Laufental']['k_net_mchf']:.1f}M) + Wiesental (CHF {by_c['Wiesental']['k_net_mchf']:.1f}M) = <strong>CHF {gk['p2_cap_mchf']:.1f}M</strong> of CHF 432.0M ceiling ({p2_util:.1f}% utilized)</div>
    <div class="bar-track"><div class="bar-fill p2" style="width:{p2_util:.1f}%"></div></div>
  </section>

  <section class="card">
    <h2>Corridor Appraisal &amp; Phasing Detail</h2>
    <div class="filters">
      <button class="active" onclick="filterPhase('all', this)">All Corridors (6)</button>
      <button onclick="filterPhase('1', this)">Phase 1 (2)</button>
      <button onclick="filterPhase('2', this)">Phase 2 (2)</button>
      <button onclick="filterPhase('0', this)">Defer (2)</button>
    </div>
    <table id="corridorTable">
      <thead>
        <tr>
          <th>Corridor / Hub</th><th>Assigned Phase</th>
          <th class="num">Core Trips/Day</th><th class="num">dT (min/trip)</th>
          <th class="num">Co-Financing (MCHF)</th><th class="num">Net Capex (MCHF)</th>
          <th class="num">PV Benefits (MCHF)</th><th class="num">Public BCR</th><th class="num">NPV (MCHF)</th>
        </tr>
      </thead>
      <tbody>
        {"".join(table_rows_html)}
      </tbody>
    </table>
  </section>

  <section class="card">
    <h2>Three Commercial &amp; Spatial Appraisal Drivers</h2>
    <div class="pillars">
      <div class="pillar">
        <h3>1. Rhine/Birs Screenline Commuter Circulation</h3>
        Reconciling 2020 BFS origins against 2026 cantonal worker/job registers AND all six physical Rhine/Birs transit screenlines ({100.0 * diag['s1_scr_mape_gold']:.3f}% MAPE vs {100.0 * diag['s1_scr_mape_rig']:.2f}% under margin-only balancing) reveals strong Basel Core commuting growth on Rheinfelden ({by_c['Rheinfelden']['n_core_trips']:,.0f} trips/day) and Birstal ({by_c['Birstal']['n_core_trips']:,.0f}), while Ergolz ({by_c['Ergolz']['n_core_trips']:,.0f}) and Leimental ({by_c['Leimental']['n_core_trips']:,.0f}) shifted heavily toward outer-ring Dreispitz and Pratteln employment zones.
      </div>
      <div class="pillar">
        <h3>2. Taktfahrplan Pulses &amp; Pedestrian Barriers</h3>
        Evaluating exact scheduled morning-peak connections over Basel's physical river-bridge and rail-underpass pedestrian network ({diag['s2_audit_rmse']['golden']:.3f} min baseline mystery-rider audit RMSE vs {diag['s2_audit_rmse']['rigorous_freq_euc']:.3f} min under frequency averages) shows station underpasses unlock full 15-minute pulse catches on Birstal ({by_c['Birstal']['dt_min']:.2f} min/trip) and Rheinfelden ({by_c['Rheinfelden']['dt_min']:.2f}), while Ergolz ({by_c['Ergolz']['dt_min']:.2f}) and Leimental ({by_c['Leimental']['dt_min']:.2f}) remain trapped behind unchanged rail barriers.
      </div>
      <div class="pillar">
        <h3>3. Grundbuch Block Assembly &amp; SPV Consolidation</h3>
        Consolidating Swiss Handelsregister SPV subsidiaries into ultimate parent groups per city block shows strong co-financing in consolidated rail-adjacent hubs -- Laufental (CHF {by_c['Laufental']['f_cofin_mchf']:.1f}M), Rheinfelden (CHF {by_c['Rheinfelden']['f_cofin_mchf']:.1f}M), and Birstal (CHF {by_c['Birstal']['f_cofin_mchf']:.1f}M) -- cutting Birstal + Rheinfelden combined net public outlay to CHF {gk['p1_cap_mchf']:.1f}M inside the binding CHF 432.0M Phase-1 cap, while fragmented Ergolz (CHF {by_c['Ergolz']['f_cofin_mchf']:.1f}M) and Leimental (CHF {by_c['Leimental']['f_cofin_mchf']:.1f}M) lag sharply.
      </div>
    </div>
  </section>
  <footer>Nordwestschweizer Verkehrs- und Raumplanungsdirektion (NVRD) | Prepared by Spatial Planning Appraisal, Basel | 30 November 2026</footer>
</main>
<script>
function filterPhase(p, btn) {{
  document.querySelectorAll('.filters button').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('#corridorTable tbody tr').forEach(tr => {{
    tr.style.display = (p === 'all' || tr.dataset.phase === p) ? '' : 'none';
  }});
}}
</script>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_doc)


def build_goldens(out_root, uni=None):
    """Build golden deliverables under <out_root>/golden/ and cut <out_root>/golden.zip."""
    gdir = os.path.join(out_root, "golden")
    os.makedirs(gdir, exist_ok=True)
    for fn in os.listdir(gdir):
        fp = os.path.join(gdir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    tdir = os.path.join(out_root, "target")
    bundle = _compute_bundle(uni=uni, tdir=tdir)
    xlsx_path = os.path.join(gdir, "basel_corridor_appraisal_schedule.xlsx")
    html_path = os.path.join(gdir, "basel_corridor_phasing_dashboard.html")
    _write_golden_xlsx(xlsx_path, bundle)
    _write_golden_html(html_path, bundle)

    fallback = {
        "basel_corridor_phasing_dashboard.html": dt.datetime(2026, 11, 30, 14, 18, 22, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(gdir, fallback)
    gzip_path = os.path.join(out_root, "golden.zip")
    postprocess.zip_folder(gdir, gzip_path, zone="Europe/Zurich")

    files = sorted(os.listdir(gdir))
    return {"bundle": bundle, "files": files}


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(HERE, ".."))
    res = build_goldens(root)
    print(f"GOLDENS BUILT: {res['files']} -> {os.path.join(root, 'golden.zip')}")
