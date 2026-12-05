#!/usr/bin/env python3
"""Comprehensive checks for ag_task7 covering SF1..SF12, LibreOffice formula evaluation, 1:1 conservation, and bands."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analysis  # noqa: E402
import core  # noqa: E402

FIGURES_PATH = os.path.join(HERE, "figures.json")
GOLDEN_XLSX = os.path.join(TASK_DIR, "golden", "pcha_hospital_benchmarking_model_2027.xlsx")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")


def run_checks():
    import zipfile
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)
    tzip_path = os.path.join(TASK_DIR, "target.zip")
    with tempfile.TemporaryDirectory() as td_z:
        with zipfile.ZipFile(tzip_path, "r") as zf:
            zf.extractall(td_z)
        data, conf = analysis.load_conformed(td_z)

    # SF1: Exact double-entry CAD episode cost bridge Base + C1 + C2 + C3
    for h in core.HOSPITALS:
        r = fig["hospitals"][h]
        calc = r["base_direct_cost"] + r["c1_hub_diag"] + r["c2_xfer_alc"] + r["c3_coding_bias"]
        assert abs(calc - r["true_episode_cost"]) < 1e-6, f"SF1 bridge mismatch on {h}"

    # SF2: Approved 2027 BC step-down & transport rates
    for h in core.HOSPITALS:
        bud = data["approved_budget"][h]
        assert abs(float(bud["alc_bed_day_rate_cad"]) - 640.0) < 1e-6, "SF2 ALC rate mismatch"
        assert abs(float(bud["interfacility_transport_cad"]) - 820.0) < 1e-6, "SF2 transport rate mismatch"

    # SF3, SF4, SF5: All 24 cross-specification variants hold exact tier call & land inside bands
    assert len(fig["variants"]) == 24, "SF3/SF4/SF5 expected 24 variants"
    for vname, vobj in fig["variants"].items():
        assert vobj["tiers"] == fig["tiers"], f"SF3/SF4/SF5 tier flip on variant {vname}"
        for fid, val in vobj["figs"].items():
            lo, hi = fig["bands"][fid]
            assert lo - 1e-6 <= val <= hi + 1e-6, f"SF3/SF4/SF5 {vname} {fid}={val} outside [{lo},{hi}]"

    # SF6: 2027 budgeted step-down occupancy valuation beats 2026 empirical shortcut on F2
    assert fig["falsification"]["F2_golden_d"] < fig["falsification"]["F2_emp26_d"] / 4.0, "SF6 F2 separation"
    assert fig["hospitals"]["PG-NORTH"]["recv_occ_2027"] > 0.96, "SF6 PG-NORTH 2027 consolidation occ"

    # SF7: CMI ratio restatement identity
    for h in core.HOSPITALS:
        r = fig["hospitals"][h]
        exp_c3 = r["base_direct_cost"] * (r["raw_cmi"] / (r["raw_cmi"] - r["bipartite_alpha"]) - 1.0)
        assert abs(exp_c3 - r["c3_coding_bias"]) < 1e-6, f"SF7 C3 ratio mismatch on {h}"

    # SF8: Exact 1:1 D1/D2/D4/D6 reconciliation
    assert conf["d1_rows"] == conf["total_episodes_2027"] == 26000, "SF8 episode count 1:1"
    tot_d4_units = sum(r["total_units"] for r in data["hub_weeks"])
    assert tot_d4_units == conf["d2_total_units"], "SF8 D2 vs D4 1:1 units"

    # SF9: Legacy Q1 facility codes & CAD_K GL units resolved
    assert conf["d1_legacy_q1"] > 5000 and conf["d4_cadk_rows"] > 30, "SF9 Layer 1 Q1 conversions"

    # SF10: Superseded DRAFT_REV1 budget rows excluded
    assert conf["d6_approved_hospitals"] == 7 and conf["d6_drafts_excluded"] == 4, "SF10 approved vs draft rows"

    # Clinical date ordering & unique D5 episode integrity + non-blank PDF verification (read atomically from target.zip!)
    import csv, datetime as dt, io, zipfile, pypdf
    def _pdate(s):
        return dt.datetime.strptime(s, "%d/%m/%Y" if "/" in s else "%Y-%m-%d").date()
    tzip = os.path.join(TASK_DIR, "target.zip")
    with zipfile.ZipFile(tzip, "r") as zf:
        ep_bounds = {}
        with io.TextIOWrapper(zf.open("inpatient_episode_abstracts_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                a, d = _pdate(r["admission_date"]), _pdate(r["discharge_date"])
                assert a <= d, f"Admission > discharge on {r['episode_id']}"
                ep_bounds[r["episode_id"]] = (a, d)
        with io.TextIOWrapper(zf.open("shared_diagnostic_orders_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                a, d = ep_bounds[r["episode_id"]]
                od = _pdate(r["order_date"])
                assert a <= od <= d, f"Order date {od} outside [{a},{d}] on {r['requisition_id']}"
        with io.TextIOWrapper(zf.open("interhospital_transfer_chains_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                a, d = ep_bounds[r["episode_id"]]
                td = _pdate(r["transfer_request_date"])
                assert a <= td < d, f"Transfer date {td} outside [{a},{d}) on {r['transfer_id']}"
                assert float(r["alc_wait_days"]) < (d - a).days + 1e-6, f"ALC wait >= LOS on {r['transfer_id']}"
        with io.TextIOWrapper(zf.open("travelling_auditor_chart_reviews_2026.tsv"), encoding="utf-8") as f:
            aud_eids = [r["episode_id"] for r in csv.DictReader(f, delimiter="\t")]
            assert len(aud_eids) == len(set(aud_eids)), "Duplicate audited episode_ids in D5"
        for fn in zf.namelist():
            if fn.endswith(".pdf"):
                pr = pypdf.PdfReader(io.BytesIO(zf.read(fn)))
                txt = "".join((p.extract_text() or "") for p in pr.pages)
                assert len(txt) >= 800, f"Blank or truncated PDF {fn}: {len(txt)} chars"
            if fn.endswith((".csv", ".tsv")):
                hdr = zf.read(fn).split(b"\n", 1)[0].decode("utf-8").lower()
                assert "day_idx" not in hdr and "_flag" not in hdr, f"SF11 forbidden helper column in {fn}: {hdr}"

    # SF12: Zero straddling bands & 0 flips across 6 +/-10% perturbations
    for h in core.HOSPITALS:
        lo, hi = fig["hospitals"][h]["band"]
        assert not (lo < 9800.0 < hi) and not (lo < 11500.0 < hi), f"SF12 straddling band on {h}: [{lo},{hi}]"
    for pn, po in fig["perturbations"].items():
        assert po["n_flips"] == 0, f"SF12 perturbation flip on {pn}"

    # Submission text hygiene
    with open(SUBMISSION_MD, encoding="utf-8") as f:
        sub = f.read()
    assert "\u2014" not in sub and "\u2013" not in sub, "Em/en dash in submission.md"

    # LibreOffice Calc live formula evaluation on golden workbook
    with tempfile.TemporaryDirectory() as td:
        out_dir = os.path.join(td, "out")
        os.makedirs(out_dir, exist_ok=True)
        tmp_in = os.path.join(td, "in.xlsx")
        shutil.copy2(GOLDEN_XLSX, tmp_in)
        lo_prof = os.path.join(td, "lo_profile")
        subprocess.run(
            ["libreoffice", f"-env:UserInstallation=file://{lo_prof}", "--headless", "--convert-to", "xlsx", "--outdir", out_dir, tmp_in],
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        eval_wb = openpyxl.load_workbook(os.path.join(out_dir, "in.xlsx"), data_only=True)
        form_wb = openpyxl.load_workbook(GOLDEN_XLSX, data_only=False)
        n_formulas = 0
        for sh in form_wb.sheetnames:
            ws_f = form_wb[sh]
            ws_v = eval_wb[sh]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        n_formulas += 1
                        val = ws_v[cell.coordinate].value
                        assert val is not None, f"Null formula eval at {sh}!{cell.coordinate}"
                        if isinstance(val, str):
                            for bad in ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:"):
                                assert bad not in val, f"Formula error {val} at {sh}!{cell.coordinate}"
        # Verify Executive Summary live values match golden figures.json!
        ws1 = eval_wb["1_Executive_Summary"]
        assert abs(float(ws1["H13"].value) - fig["golden"]["A_system_weighted_episode_cost"]) < 0.5
        assert abs(float(ws1["K13"].value) - fig["golden"]["A_system_total_spend_m"]) < 0.1
        assert abs(float(ws1["C17"].value) - fig["golden"]["C1_kamloops_hub_diag_cost"]) < 0.5
        assert abs(float(ws1["C18"].value) - fig["golden"]["C2_princegeorge_transfer_alc_cost"]) < 0.5
        assert abs(float(ws1["C19"].value) - fig["golden"]["C3_vernon_coding_bias_cost"]) < 0.5
        assert n_formulas >= 70, f"Too few live formulas: {n_formulas}"

    print(f"PASS ag_task7 checks.py: SF1..SF12 verified, 0 straddling bands, 24/24 variants, 6/6 perturbations, {n_formulas} LibreOffice live formulas OK.")


if __name__ == "__main__":
    run_checks()
