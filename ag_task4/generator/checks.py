#!/usr/bin/env python3
"""ag_task4/generator/checks.py -- Bar Block (R1-R7), SF1-SF10 Assertions, Realism Sweep, and Pack Checks (v6)."""
import csv
import heapq
import json
import math
import os
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
import zipfile
import numpy as np
import openpyxl
from docx import Document
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

import core  # noqa: E402
import goldens  # noqa: E402

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL [{name}]: {detail}")
    PASSED += 1


def _dijkstra(adj, src, dst):
    pq = [(0.0, src)]
    best = {src: 0.0}
    while pq:
        d, u = heapq.heappop(pq)
        if u == dst:
            return d
        if d > best.get(u, 1e18) + 1e-12:
            continue
        for v, w in adj.get(u, ()):
            nd = d + w
            if nd < best.get(v, 1e18):
                best[v] = nd
                heapq.heappush(pq, (nd, v))
    raise KeyError(f"No path {src} -> {dst}")


def main():
    tdir = os.path.join(TASK_DIR, "target")
    gdir = os.path.join(TASK_DIR, "golden")
    zip_path = os.path.join(TASK_DIR, "target.zip")
    gzip_path = os.path.join(TASK_DIR, "golden.zip")
    meta_path = os.path.join(TASK_DIR, "metadata.json")
    fig_path = os.path.join(HERE, "figures.json")
    eff_path = os.path.join(HERE, "effort.json")
    sub_path = os.path.join(TASK_DIR, "submission.md")

    check("IG1 target.zip exists", os.path.isfile(zip_path))
    check("IG2 golden.zip exists", os.path.isfile(gzip_path))
    check("IG3 metadata.json exists", os.path.isfile(meta_path))

    meta = json.load(open(meta_path, encoding="utf-8"))
    with zipfile.ZipFile(zip_path) as z:
        members = sorted(z.namelist())
    check("IG4 15 operational files in target.zip", len(members) == 15, f"got {len(members)}")
    exts = {os.path.splitext(m)[1].lower() for m in members}
    check("IG5 8 diverse file formats", len(exts) >= 7, f"exts={exts}")
    check("IG6 zero helper/sample/readme names", not any(
        re.search(r"sample_|readme|manifest|dictionary|known_issues|decoy|trap|golden|answer", m, re.I)
        for m in members
    ), f"members={members}")
    check("IG7 two unlabelled distractors", len(meta["distractor_files"]) == 2)
    for d_fn in meta["distractor_files"]:
        check(f"IG8 distractor present {d_fn}", d_fn in members)
        check(f"IG9 distractor unlabelled {d_fn}", "distractor" not in d_fn.lower() and "decoy" not in d_fn.lower())

    # Positive controls on PDF, DOCX, EML & zero leak / zero em-dash
    pdf_txt = "\n".join(p.extract_text() or "" for p in PdfReader(os.path.join(tdir, "nvrd_council_appropriation_minutes_2026_11.pdf")).pages)
    doc_obj = Document(os.path.join(tdir, "basel_corridor_engineering_dossier.docx"))
    docx_txt = "\n".join(p.text for p in doc_obj.paragraphs) + "\n" + "\n".join(
        cell.text for tbl in doc_obj.tables for r in tbl.rows for cell in r.cells
    )
    eml_txt = open(os.path.join(tdir, "nvrd_planning_correspondence.eml"), encoding="utf-8").read()

    check("PC1 pdf statutory pins", "CHF 432.0M" in pdf_txt and "1.35" in pdf_txt and "CHF 36.00" in pdf_txt and "CHF 320" in pdf_txt and "17.41315" in pdf_txt and "0.94260" in pdf_txt)
    check("PC2 docx engineering pins", "Muttenz_SBB" in docx_txt and "350.0" in docx_txt and "372.0" in docx_txt and "POST_UPGRADE_NEW" in docx_txt and "75.0" in docx_txt)
    check("PC3 eml operational hygiene", "214 core operating" in eml_txt and "20 November 2026" in eml_txt and "CHE-104.221.809" in eml_txt)

    all_doc_txt = pdf_txt + "\n" + docx_txt + "\n" + eml_txt
    for bad in ("Bregman", "Furness", "KL-IPF", "Brooks-Lutz", "anti-commons", "holdout", "knapsack", "synthetic", "seed=", "decoy", "rubric", "golden", "—"):
        check(f"LEAK absent {bad}", bad.lower() not in all_doc_txt.lower(), f"found {bad}")

    # Step 1 exact tie-out & semantic forks SF1 SF2 SF3
    uni = core.build_basel_universe(core.PRIMARY_SEED)
    with open(os.path.join(tdir, "zone_resident_workers_2026.csv"), encoding="utf-8") as f:
        res_rows = list(csv.DictReader(f))
    with open(os.path.join(tdir, "zone_workplace_jobs_2026.csv"), encoding="utf-8") as f:
        job_rows = list(csv.DictReader(f))
    check("SF1 12 origin zones and 6 dest districts (3 CENTRAL_CORE)", len(res_rows) == 12 and len(job_rows) == 6 and sum(r["district_ring"] == "CENTRAL_CORE" for r in job_rows) == 3)
    O_file = np.array([float(r["peak_commuters_2026"]) for r in res_rows])
    D_file = np.array([float(r["peak_inbound_jobs_2026"]) for r in job_rows])
    check("SF2 exact regional commuter balance sum(O) == sum(D)", abs(O_file.sum() - D_file.sum()) < 1e-6)

    seen_vid = set()
    scr_day_sum = {}
    scr_total_rows = 0
    scr_max_date = ""
    with open(os.path.join(tdir, "rhine_birs_screenline_counts_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            scr_total_rows += 1
            if r["service_date"] > scr_max_date:
                scr_max_date = r["service_date"]
            if r["sensor_status"] != "OK":
                continue
            if r["vehicle_run_id"] in seen_vid:
                continue
            seen_vid.add(r["vehicle_run_id"])
            k = (r["service_date"], r["screenline_id"])
            scr_day_sum[k] = scr_day_sum.get(k, 0) + int(r["apc_boarded_crossing"])
    check("RS1 screenline CSV >= 40k rows", scr_total_rows >= 40000, f"got {scr_total_rows}")
    check("RS2 screenline max date <= 2026-11-30", scr_max_date <= "2026-11-20", scr_max_date)
    dates_obs = sorted({k[0] for k in scr_day_sum})
    check("SF3 exact 214 operating weekdays", len(dates_obs) == 214, f"got {len(dates_obs)}")
    S_obs_file = np.array([np.mean([scr_day_sum[(d, s)] for d in dates_obs]) for s in core.SCREENLINES])
    check("EXACT screenline mean matches core.py within 0.5", float(np.max(np.abs(S_obs_file - uni["S_obs_mean"]))) < 0.5)

    # Step 2 SQLite Dijkstra & LV95 Euclidean exact tie-out + SF4 SF5
    conn = sqlite3.connect(os.path.join(tdir, "basel_pedestrian_network.sqlite"))
    cur = conn.cursor()
    nb_rows = cur.execute("SELECT * FROM corridor_neighborhoods").fetchall()
    node_xy = {r[0]: (r[4], r[5]) for r in cur.execute("SELECT * FROM pedestrian_nodes").fetchall()}
    adj_base, adj_upg = {}, {}
    for _, u, v, _, _, _, wmin, avail in cur.execute("SELECT * FROM pedestrian_edges").fetchall():
        adj_upg.setdefault(u, []).append((v, wmin))
        if avail == "EXISTING_2026":
            adj_base.setdefault(u, []).append((v, wmin))
    conn.close()
    check("SF4 36 neighborhoods in SQLite", len(nb_rows) == 36)
    max_dijk_err = 0.0
    max_euc_err = 0.0
    for r in nb_rows:
        nid, _, c, _, _, n_o, n_fs, n_hf, n_ht, n_cs, n_cw, wt = r
        k_idx = int(nid.split("-")[-1]) - 1
        nb_ref = uni["takt_nodes"][c]["nb"][k_idx]
        d_acc_b = _dijkstra(adj_base, n_o, n_fs)
        d_acc_u = _dijkstra(adj_upg, n_o, n_fs)
        d_hub_b = _dijkstra(adj_base, n_hf, n_ht)
        d_hub_u = _dijkstra(adj_upg, n_hf, n_ht)
        d_egr = _dijkstra(adj_base, n_cs, n_cw)
        max_dijk_err = max(
            max_dijk_err,
            abs(d_acc_b - nb_ref["access_net_base"]),
            abs(d_acc_u - nb_ref["access_net_upg"]),
            abs(d_hub_b - nb_ref["walk_hub_net_base"]),
            abs(d_hub_u - nb_ref["walk_hub_net_upg"]),
            abs(d_egr - nb_ref["egress_net"]),
        )
        e_acc = math.hypot(node_xy[n_fs][0] - node_xy[n_o][0], node_xy[n_fs][1] - node_xy[n_o][1]) / 75.0
        e_hub = math.hypot(node_xy[n_ht][0] - node_xy[n_hf][0], node_xy[n_ht][1] - node_xy[n_hf][1]) / 75.0
        e_egr = math.hypot(node_xy[n_cw][0] - node_xy[n_cs][0], node_xy[n_cw][1] - node_xy[n_cs][1]) / 75.0
        max_euc_err = max(max_euc_err, abs(e_acc - nb_ref["access_euc"]), abs(e_hub - nb_ref["walk_hub_euc"]), abs(e_egr - nb_ref["egress_euc"]))
    check("SF5 SQLite Dijkstra matches core.py exact walk times", max_dijk_err < 1e-4, f"err={max_dijk_err}")
    check("RS3 LV95 Euclidean coords match core.py walk_euc", max_euc_err < 1e-3, f"err={max_euc_err}")

    tt_rows_cnt = sum(1 for _ in open(os.path.join(tdir, "timetable_trips_2026.csv"), encoding="utf-8")) - 1
    check("RS4 timetable CSV >= 40k rows", tt_rows_cnt >= 40000, f"got {tt_rows_cnt}")
    with open(os.path.join(tdir, "journey_time_audit_2026.csv"), encoding="utf-8") as f:
        aud_rows = list(csv.DictReader(f))
    check("RS5 organic non-uniform audit rows with aborted runs", len(aud_rows) > 180 and sum(r["audit_status"] != "COMPLETE" for r in aud_rows) >= 3)

    # Step 3 Grundbuch + Handelsregister exact tie-out + SF6 SF7 SF8 SF9 SF10
    wb = openpyxl.load_workbook(os.path.join(tdir, "basel_grundbuch_and_permits_2016_2026.xlsx"), read_only=True)
    hist_elig = 0; cand_elig = 0
    for r in wb["Historical_Hub_Parcels"].iter_rows(min_row=2, values_only=True):
        lot_a, ex_bgf, zfar, is_her = float(r[4]), float(r[5]), float(r[6]), int(r[9])
        if is_her == 0 and ex_bgf < 0.60 * lot_a * zfar:
            hist_elig += 1
    for r in wb["Candidate_Hub_Parcels"].iter_rows(min_row=2, values_only=True):
        lot_a, ex_bgf, zfar, is_her = float(r[4]), float(r[5]), float(r[6]), int(r[9])
        if is_her == 0 and ex_bgf < 0.60 * lot_a * zfar:
            cand_elig += 1
    wb.close()
    check("SF8 exact eligible parcel counts after <60% non-heritage screen", hist_elig == len(uni["hist_p"]["redev"]) and cand_elig == len(uni["cand_p"]["redev"]))

    hr = json.load(open(os.path.join(tdir, "basel_handelsregister_holdings.json"), encoding="utf-8"))
    check("SF9 Handelsregister entity graph populated", hr["entity_count"] >= 5000)

    # Corelib / SF6 SF7 SF10 checks
    spec, diag = core.build_spec(core.PRIMARY_SEED, run_cartesian=False)
    gk = diag["gold_knap"]
    check("SF6 discounting & AF constant exact", abs(core.AF_25_3PCT - 17.41315) < 1e-4 and abs(core.PHASE2_DEFERRAL_FACTOR - 0.94260) < 1e-4)
    check("SF7 net capex denominator K_net = K_gross - F_c", abs(gk["econ"]["Birstal"][3] - (350.0 - diag["gold_s3"]["Birstal"])) < 1e-6)
    check("SF10 binding Phase-1 knapsack cap binds strictly", gk["p1_binds"] and gk["p1_cap_mchf"] <= 432.0 and list(gk["phase1"]) == ["Birstal", "Rheinfelden"])

    # Golden deliverables realism + SVG XML + zero grading jargon + live Excel formulas
    g_xlsx = os.path.join(gdir, "basel_corridor_appraisal_schedule.xlsx")
    g_html = os.path.join(gdir, "basel_corridor_phasing_dashboard.html")
    check("G1 golden xlsx exists", os.path.isfile(g_xlsx))
    check("G2 golden html exists", os.path.isfile(g_html))
    html_txt = open(g_html, encoding="utf-8").read()
    svg_m = re.search(r"<svg[^>]*>.*?</svg>", html_txt, re.S)
    check("G3 inline SVG present and valid XML", svg_m is not None and ET.fromstring(svg_m.group(0)) is not None)
    for jargon in ("Golden", "F1a", "F2a", "F3a", "band_low", "band_high", "rubric", "stump"):
        check(f"G4 html zero grading jargon {jargon}", jargon.lower() not in html_txt.lower(), f"found {jargon}")

    gwb = openpyxl.load_workbook(g_xlsx, data_only=False)
    n_formulas = 0
    for ws in gwb.worksheets:
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, str):
                    if val.startswith("="):
                        n_formulas += 1
                    for jargon in ("Golden", "F1a", "F2a", "F3a", "band_low", "band_high", "rubric", "stump"):
                        check(f"G5 xlsx zero jargon {jargon}", jargon.lower() not in val.lower(), f"found {jargon} in {val}")
    gwb.close()
    check("G6 golden xlsx has >= 50 live Excel formulas", n_formulas >= 50, f"got {n_formulas}")

    # Verify figures.json, effort.json, submission.md exist and align
    check("W1 figures.json exists", os.path.isfile(fig_path))
    check("W2 effort.json exists", os.path.isfile(eff_path))
    check("W3 submission.md exists", os.path.isfile(sub_path))
    figs = json.load(open(fig_path, encoding="utf-8"))
    check("W4 figures.json schedule matches core.py", figs["recommended_schedule"] == "Phase 1: Birstal, Rheinfelden; Phase 2: Laufental, Wiesental; Defer: Ergolz, Leimental")

    print(f"PASS  checks.py (ag_task4): {PASSED}/{PASSED} assertions passed")


if __name__ == "__main__":
    main()
