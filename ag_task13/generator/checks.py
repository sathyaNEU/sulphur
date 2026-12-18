#!/usr/bin/env python3
"""ag_task13/generator/checks.py -- 45+ assertions covering R1..R7 bar block, SF1..SF10, realism, input gates, and distractors."""
import csv
import datetime as dt
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from collections import Counter

import numpy as np
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.abspath(os.path.join(HERE, ".."))
TDIR = os.path.join(TASK, "target")
GDIR = os.path.join(TASK, "golden")
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core
import pack

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError("FAIL [%s]: %s" % (name, detail))
    PASSED += 1


def _load_etl_module():
    etl_path = os.path.join(GDIR, "wbmpa_h2_2027_conformance_etl.py")
    prev = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("shipped_etl", etl_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev


def main():
    world = core.generate_wbmpa_utility_database(core.DEFAULT_SEED)
    spec, sm = core.build_spec(core.DEFAULT_SEED, verbose=False)
    figs = json.load(open(os.path.join(HERE, "figures.json")))
    eff = json.load(open(os.path.join(HERE, "effort.json")))
    meta = json.load(open(os.path.join(TASK, "metadata.json")))
    etl_mod = _load_etl_module()
    etl = etl_mod.run_conformance_etl(TDIR, output_csv=None)

    # --- Input gates (1..6) ---
    files = sorted(os.listdir(TDIR))
    check("IG1_file_count_ge_10", len(files) >= 10, "got %d" % len(files))
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("IG2_diverse_formats", len(exts) >= 6, "exts=%s" % sorted(exts))
    bus_rows = sum(1 for _ in open(os.path.join(TDIR, "substation_69kv_bus_loads_2027.csv"))) - 1
    cis_rows = sum(1 for _ in open(os.path.join(TDIR, "cis_standard_billing_2026_2028.csv"))) - 1
    miso_rows = sum(1 for _ in open(os.path.join(TDIR, "miso_wholesale_settlements_2027.csv"))) - 1
    check("IG3_large_csv_ge_20k", bus_rows >= 20000 and cis_rows >= 20000, "bus=%d cis=%d" % (bus_rows, cis_rows))
    check("IG4_second_large_csv", miso_rows >= 10000, "miso=%d" % miso_rows)
    check("IG5_distractors_ge_2", len(meta["distractor_files"]) >= 2, str(meta["distractor_files"]))
    for df in meta["distractor_files"]:
        check("IG6_distractor_present_%s" % df, os.path.exists(os.path.join(TDIR, df)))

    # --- Bar block R1..R7 (7..20) ---
    # R1 raw material: no pre-solved regime, export MWh, or 69 kV loss columns in target/
    with open(os.path.join(TDIR, "der_interconnection_permits.tsv")) as fh:
        hdr = next(csv.reader(fh, delimiter="\t"))
        check("R1_no_active_regime_col", "active_regime" not in hdr and "edg_export_mwh" not in hdr, str(hdr))
    with open(os.path.join(TDIR, "der_billing_ledger_2026_2028.csv")) as fh:
        hdr = next(csv.reader(fh))
        check("R1_no_edg_col_in_ledger", "active_regime" not in hdr and "edg_export_mwh" not in hdr, str(hdr))
    with open(os.path.join(TDIR, "scada_69kv_tie_monitors_2027.csv")) as fh:
        hdr = next(csv.reader(fh))
        check("R1_no_total_loss_in_scada", "total_69kv_loss_mwh" not in hdr and "loss_mw" not in hdr, str(hdr))
    check("R1_pack_reproduces_S1", abs(etl["s1"]["total_bnd_mwh"] - sm["s1_gold"]["total_bnd_mwh"]) < 2.0)
    check("R1_pack_reproduces_S2", abs(etl["s2"]["settlement_usd"] - sm["s2_gold"]["settlement_usd"]) < 500.0)
    check("R1_pack_reproduces_S3", abs(etl["s3"]["total_69kv_loss_mwh"] - sm["s3_gold"]["total_69kv_loss_mwh"]) < 2.0)

    # R2 neutral mess: S7/S55 and H1 rows exist, clean S105/H2 reproduces exact control totals
    vintages = Counter(r["statement_vintage"] for r in csv.DictReader(open(os.path.join(TDIR, "miso_wholesale_settlements_2027.csv"))))
    check("R2_miso_vintages_present", vintages["S7"] > 4000 and vintages["S55"] > 3800 and vintages["S105"] > 4416, str(vintages))
    check("R2_miso_s105_exact_supply", abs(etl["miso"]["net_native_supply_mwh"] - world["net_native_supply_mwh"]) < 0.5)
    check("R2_miso_s105_exact_cost", abs(etl["miso"]["net_wholesale_cost_usd"] - world["net_wholesale_cost_usd"]) < 5.0)

    # R3 hurried figures outside every band with margin
    for r_obj in eff["results"]:
        if r_obj["id"] in ("R2", "R3", "R4"):
            for k, bnd in r_obj["bands"].items():
                hv = r_obj["passes"]["careful"][k]
                check("R3_hurried_outside_%s" % k, hv < bnd[0] or hv > bnd[1], "hv=%s band=%s" % (hv, bnd))

    # R4 no plant: positive control + absence of banned authoring/leak strings in PDF and memo
    pdf_raw = "\n".join((p.extract_text() or "") for p in PdfReader(os.path.join(TDIR, "iurc_cause_46182_filing_order.pdf")).pages)
    pdf_text = re.sub(r"\s+", " ", pdf_raw)
    memo_text = open(os.path.join(TDIR, "wbmpa_metering_operations_memo.txt"), encoding="utf-8").read()
    check("R4_pdf_positive_control", "Cause No. 46182" in pdf_text and "$53.65/MWh" in pdf_text, "PDF extract missing pin")
    check("R4_memo_positive_control", "Curtis Halvorsen" in memo_text and "S105" in memo_text, "Memo extract missing pin")
    for bad in ("synthetic", "simulated", "planted", "decoy", "golden", "ground truth", "rubric", "seed=", "Newton-Raphson", "uniform daily proration fails", "co-flow vs counter-flow"):
        check("R4_no_leak_pdf_%s" % bad, bad.lower() not in pdf_text.lower(), bad)
        check("R4_no_leak_memo_%s" % bad, bad.lower() not in memo_text.lower(), bad)

    # R5 no one thing & R6 one-fact test (verified via core.py factorial & one_fact_shortcut)
    check("R5_all_3_single_drops_flip", len({tuple(j["dropped"]["answer"]) for j in eff["factorial"]["judgments"] if j["kind"] == "stump"}) == 3)
    for j in eff["factorial"]["judgments"]:
        if j["kind"] == "stump":
            check("R5_alone_still_wrong_%s" % j["id"], j["alone"]["answer"] != eff["factorial"]["golden_answer"])
            check("R6_hint_rescues_one_%s" % j["id"], len(j["alone"]["results_rescued"]) == 1)

    # R7 rivals: 0/2,197 Cartesian flips and min margin >= 0.45 on every statutory line
    check("R7_zero_cartesian_flips", sm["cart_flips"] == 0, "flips=%d" % sm["cart_flips"])
    for m, marg in sm["min_margins"].items():
        check("R7_margin_%s" % m, marg >= 0.45, "margin=%.4f" % marg)

    # --- Semantic forks SF1..SF10 (21..30) ---
    check("SF1: s105 pinned in pdf", "S105" in pdf_text and "superseding preliminary S7" in pdf_text)
    check("SF2: fixed est 4416h pinned", "2027-07-01 00:00" in pdf_text and "4,416" in pdf_text)
    check("SF3: calendar period pinned", "actual physical electricity delivered" in pdf_text and "124.50" in pdf_text)
    check("SF4: ami 268 meters dropout", sum(etl["s1"]["ami_meter_counts"].values()) == 268)
    check("SF5: forfeiture clause pinned", "2022-07-01" in pdf_text and "10.0%" in pdf_text and "grid-exporting battery storage" in pdf_text)
    check("SF6: effective month pinned", "effective in the billing month of the event" in pdf_text)
    check("SF7: edg 125 lmp and dr pinned", "1.25 times" in pdf_text and "$8.40/kW-month" in pdf_text)
    check("SF8: purpa qf excluded pinned", "PURPA Qualifying Facility" in pdf_text)
    check("SF9: ferc inc loss pinned", "Loss_69kV_Full(t) - Loss_69kV_Without_Coop(t)" in pdf_text)
    check("SF10: all 4 ratios pinned", all(k in pdf_text for k in ("PCA_Tracker_Rate", "DER_Cost_Shift_Ratio", "Coop_Wheeling_Loss_Surcharge", "Agency_Native_UFE_Rate")))

    # --- Realism sweep (31..40) ---
    # No constant-step DER IDs and NO stride-8 telemetry pattern!
    permit_rows = list(csv.DictReader(open(os.path.join(TDIR, "der_interconnection_permits.tsv")), delimiter="\t"))
    der_nums = [int(r["account_id"].split("-")[-1]) for r in permit_rows]
    der_diffs = set(np.diff(sorted(der_nums)))
    check("RS1_der_ids_non_constant_step", len(der_diffs) >= 5, "diffs=%s" % sorted(der_diffs))
    tel_ids = {json.loads(l)["account_id"] for l in open(os.path.join(TDIR, "der_inverter_telemetry_log_2027.ndjson"))}
    check("RS2_exact_41_telemetry_sites", len(tel_ids) == 41, "got %d" % len(tel_ids))
    tel_pos = [i for i, r in enumerate(permit_rows) if r["account_id"] in tel_ids]
    tel_gaps = set(np.diff(tel_pos))
    check("RS3_no_stride8_telemetry", tel_gaps != {8} and len(tel_gaps) >= 5, "gaps=%s" % sorted(tel_gaps))

    # 67 distinct route_id values and non-uniform batch counts across CIS routes
    cis_by_route = Counter(r["route_id"] for r in csv.DictReader(open(os.path.join(TDIR, "cis_standard_billing_2026_2028.csv"))))
    check("RS4_exact_67_unique_routes", len(cis_by_route) == 67, "got %d" % len(cis_by_route))
    check("RS4b_non_uniform_route_counts", len(set(cis_by_route.values())) >= 15, "distinct=%d" % len(set(cis_by_route.values())))

    # No dates after as_of 2028-04-21 in CIS or MISO
    max_post = max(r["bill_post_date"] for r in csv.DictReader(open(os.path.join(TDIR, "cis_standard_billing_2026_2028.csv"))))
    check("RS5_no_cis_date_after_asof", max_post <= "2028-04-21", "max=%s" % max_post)
    max_miso_post = max(r["posted_date"] for r in csv.DictReader(open(os.path.join(TDIR, "miso_wholesale_settlements_2027.csv"))))
    check("RS6_no_miso_date_after_asof", max_miso_post <= "2028-04-21", "max=%s" % max_miso_post)

    # Organic SCADA dropout rate (1.5%..3.8%) & voltage envelope healthy
    drop_pct = 100.0 * (1.0 - etl["s3"]["scada_obs_hours"] / 4416.0)
    check("RS7_organic_scada_dropouts", 1.5 <= drop_pct <= 3.8, "drop=%.2f%%" % drop_pct)
    check("RS8_voltage_envelope_realistic", 0.885 <= etl["s3"]["vmin_pu"] <= 0.94 and 1.02 <= etl["s3"]["vmax_pu"] <= 1.03,
          "V=[%.3f, %.3f]" % (etl["s3"]["vmin_pu"], etl["s3"]["vmax_pu"]))

    # Physical cross-checks confirm golden dominance
    check("RS9_scada_tie_mae_lt_0_5pct", etl["s3"]["scada_monitor_mae_pct"] < 0.5, "mae=%.3f%%" % etl["s3"]["scada_monitor_mae_pct"])
    check("RS10_telemetry_41site_err_lt_0_2pct", etl["s2"]["telemetry_edg_err_pct"] < 0.2, "err=%.3f%%" % etl["s2"]["telemetry_edg_err_pct"])

    # --- Distractor deletion tests (41..43) ---
    base_csv = open(os.path.join(GDIR, "wbmpa_h2_2027_filing_conformance.csv"), encoding="utf-8").read()
    for df in meta["distractor_files"]:
        tmp = tempfile.mkdtemp(prefix="chk-dist-")
        try:
            shutil.copytree(TDIR, os.path.join(tmp, "target"))
            os.remove(os.path.join(tmp, "target", df))
            out_csv = os.path.join(tmp, "out.csv")
            etl_mod.run_conformance_etl(os.path.join(tmp, "target"), out_csv)
            check("DIST_delete_%s_invariant" % df, open(out_csv, encoding="utf-8").read() == base_csv, "CSV changed!")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # --- Golden ZIP & deliverables tie-out (44..47) ---
    with zipfile.ZipFile(os.path.join(TASK, "golden.zip")) as zf:
        gnames = sorted(zf.namelist())
    check("GOLD1_exact_3_files_in_zip", gnames == sorted(meta["deliverables"]), str(gnames))
    csv_map = {r["metric_code"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(GDIR, "wbmpa_h2_2027_filing_conformance.csv")))}
    check("GOLD2_csv_matches_figures_s1", abs(csv_map["S1_TOTAL_BND"] - figs["step1_results"]["S1_TOTAL_BND"]) < 1.0)
    check("GOLD3_csv_matches_figures_s2", abs(csv_map["S2_DER_SETTLEMENT_USD"] / 1e6 - figs["step2_results"]["S2_DER_SETTLEMENT_USD"]) < 0.002)
    check("GOLD4_csv_matches_figures_s3", abs(csv_map["S3_COOP_INC_COST_USD"] / 1e6 - figs["step3_results"]["S3_COOP_INC_COST_USD"]) < 0.002)

    print("CHECKS PASS (%d assertions)" % PASSED)


if __name__ == "__main__":
    main()
