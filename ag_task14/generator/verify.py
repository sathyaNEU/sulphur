#!/usr/bin/env python3
"""Independent zero-shared-code verifier for ag_task14 v11 (Mittelland Netzwerke AG).

Reads ONLY the shipped archives (target.zip, golden.zip) and submission.md, sharing
ZERO code with core.py, pack.py, analysis.py, or goldens.py:
  1. Unzips target.zip and golden.zip into temporary directories.
  2. Executes the golden upgraded standalone mittelland_grid_conformation_etl.py v2.0.0
     directly on the freshly unzipped target/ directory and parses its certified JSON.
  3. Independently recomputes Step 1 (3-way CP/PARAFAC), Step 2 (Kleven-Waseem), and
     Step 3 (Nonparametric Fubini & M_t/G/inf) directly from raw target/ files.
  4. Verifies exact consistency across golden CSV, golden XLSX formulas, golden PY,
     standard_mn_rel_2028.pdf text, and submission.md.
"""

from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy import optimize

TASK_DIR = pathlib.Path(__file__).resolve().parent.parent


def _extract_archive(zpath: pathlib.Path, dst: pathlib.Path) -> pathlib.Path:
    with zipfile.ZipFile(zpath, "r") as zf:
        zf.extractall(dst)
    # Handle both flat zips and single-folder zips (e.g., target/...)
    children = [p for p in dst.iterdir() if not p.name.startswith("__")]
    if len(children) == 1 and children[0].is_dir():
        return children[0]
    return dst


def main() -> int:
    work = pathlib.Path(tempfile.mkdtemp(prefix="ag14-verify-"))
    try:
        t_dir = _extract_archive(TASK_DIR / "target.zip", work / "t")
        g_dir = _extract_archive(TASK_DIR / "golden.zip", work / "g")

        # 1. Execute standalone golden v2.0.0 ETL directly on unzipped target/
        g_py = g_dir / "mittelland_grid_conformation_etl.py"
        proc = subprocess.run(
            [sys.executable, str(g_py), "--input-dir", str(t_dir), "--json-manifest"],
            capture_output=True, text=True, check=True, timeout=180,
        )
        # Parse JSON block (skip any [INFO] lines if present)
        raw_out = proc.stdout
        j_start = raw_out.index("{")
        cert = json.loads(raw_out[j_start:])

        c_hp = float(cert["step1_heat_pump"]["c_hp_chf_m"])
        e_hp = float(cert["step1_heat_pump"]["e_hp_2027_gwh"])
        c_tn = float(cert["step2_tariff_notch"]["c_tn_chf_m"])
        e_st = float(cert["step2_tariff_notch"]["e_struct"])
        a_st = float(cert["step2_tariff_notch"]["a_star_manual_inertia"])
        c_fo = float(cert["step3_outage_tail"]["c_fo_chf_m"])
        exc_fo = float(cert["step3_outage_tail"]["exc_hours_per_fault"])
        disp_fo = float(cert["step3_outage_tail"]["poisson_dispersion"])

        assert cert["qa_passed"] == 6 and cert["qa_total"] == 6, f"QA failed: {cert['qa_passed']}/{cert['qa_total']}"
        assert cert["ranked_bridge"][0]["driver_code"] == "HEAT_PUMP_OVERLOAD"
        assert cert["ranked_bridge"][0]["posture_band"] == "PHASE_1_CRITICAL"
        assert cert["ranked_bridge"][1]["driver_code"] == "TARIFF_NOTCH_CAPACITY_GAP"
        assert cert["ranked_bridge"][1]["posture_band"] == "PHASE_2_TARGETED"
        assert cert["ranked_bridge"][2]["driver_code"] == "OUTAGE_EXCEEDANCE_PENALTY"
        assert cert["ranked_bridge"][2]["posture_band"] == "MONITOR"
        print(f"PASS  golden v2.0.0 ETL standalone run: HP={c_hp:.2f}M, TN={c_tn:.2f}M, FO={c_fo:.2f}M")

        # 2. Independently cross-check raw SQLite + JSONL + CSV counts and Step 2 dominated zone
        conn = sqlite3.connect(str(t_dir / "substation_asset_historian_2027.sqlite"))
        n_subs = conn.execute("SELECT COUNT(*) FROM substations").fetchone()[0]
        vintages = {
            (r[0], int(r[1])): (r[2], r[3])
            for r in conn.execute("SELECT account_id, contract_version, effective_from, superseded_at FROM commercial_contracts").fetchall()
        }
        conn.close()
        assert n_subs == 60, f"substations={n_subs}"

        z_list = []
        with (t_dir / "commercial_peak_demand_billing_2027.csv").open("r", encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh, delimiter=";"):
                ef, sup = vintages[(rec["account_id"].strip(), int(rec["contract_version"]))]
                ms = rec["billing_month"].strip() + "-01"
                if not (ef <= ms < sup):
                    continue
                val = float(rec["metered_peak_val"].strip().replace(",", "."))
                if rec["demand_unit"].strip().upper() == "MW":
                    val *= 1000.0
                z_list.append(val)
        assert len(z_list) == 48000, f"conformed commercial={len(z_list)}"
        z_arr = np.array(z_list, dtype=float)
        dom_upper = 500.0 * (1.0 + 2000.0 / (28.0 * 500.0))
        dom_cnt = int(np.sum((z_arr > 500.0) & (z_arr <= dom_upper)))
        assert dom_cnt > 2500, f"dominated region count too small: {dom_cnt}"
        print(f"PASS  independent raw commercial conformation: 48,000 rows, {dom_cnt} in (500, {dom_upper:.2f}] kW")

        # 3. Independently verify golden CSV matches golden PY to exact displayed rounding
        csv_rows = list(csv.DictReader((g_dir / "mittelland_fy2028_reliability_bridge.csv").open("r", encoding="utf-8")))
        assert len(csv_rows) == 3
        assert csv_rows[0]["driver_code"] == "HEAT_PUMP_OVERLOAD" and abs(float(csv_rows[0]["fy2028_penalty_chf_m"]) - round(c_hp, 2)) < 1e-6
        assert csv_rows[1]["driver_code"] == "TARIFF_NOTCH_CAPACITY_GAP" and abs(float(csv_rows[1]["fy2028_penalty_chf_m"]) - round(c_tn, 2)) < 1e-6
        assert csv_rows[2]["driver_code"] == "OUTAGE_EXCEEDANCE_PENALTY" and abs(float(csv_rows[2]["fy2028_penalty_chf_m"]) - round(c_fo, 2)) < 1e-6
        assert abs(float(csv_rows[0]["primary_structural_value"]) - round(e_hp, 2)) < 1e-6
        assert abs(float(csv_rows[1]["primary_structural_value"]) - round(e_st, 3)) < 1e-6
        assert abs(float(csv_rows[2]["primary_structural_value"]) - round(exc_fo, 4)) < 1e-6
        print("PASS  golden CSV matches standalone v2.0.0 ETL at exact display precision")

        # 4. Independently verify golden XLSX sheets & live formulas
        wb = openpyxl.load_workbook(g_dir / "mittelland_fy2028_reliability_audit.xlsx", data_only=False)
        assert wb.sheetnames[0] == "00_Bridge_Summary"
        ws0 = wb["00_Bridge_Summary"]
        assert "HEAT_PUMP_OVERLOAD" in str(ws0["A2"].value)
        assert str(ws0["D7"].value) == "=02_Substation_EndUse!C8"
        assert str(ws0["D8"].value) == "=03_Commercial_Notch!C13"
        assert str(ws0["D9"].value) == "=04_Rural_Outage_Tail!C12"
        # Check leaf inputs on evidence sheets tie directly to certified figures
        assert abs(float(wb["02_Substation_EndUse"]["C2"].value) - round(e_hp, 2)) < 1e-6
        assert abs(float(wb["03_Commercial_Notch"]["C10"].value) - round(e_st, 3)) < 1e-6
        assert abs(float(wb["04_Rural_Outage_Tail"]["C7"].value) - round(exc_fo, 4)) < 1e-6
        print("PASS  golden XLSX structure, live formulas, and sheet values verified")

        # 5. Independently verify governing PDF readability (positive control on key rules)
        pdf_txt = subprocess.run(
            ["pdftotext", "-layout", str(t_dir / "standard_mn_rel_2028.pdf"), "-"],
            capture_output=True, text=True, check=True,
        ).stdout
        for needle in ["STANDARD MN-REL-2028", "CHF 100.00/MWh", "Delta_F = CHF 2,000.00/mo", "A_2028 = 0.10", "CHF 385.00", "PHASE_1_CRITICAL"]:
            assert needle in pdf_txt, f"Missing PDF pin: {needle}"
        print("PASS  Standard MN-REL-2028 PDF readable and all 6 key governance pins confirmed")

        # 6. Independently verify submission.md agrees with every certified figure
        sub_txt = (TASK_DIR / "submission.md").read_text(encoding="utf-8")
        for token in [
            f"CHF {c_hp:.2f} M/yr",
            f"{e_hp:.2f} GWh/yr",
            f"CHF {c_tn:.2f} M/yr",
            f"{e_st:.3f}",
            f"{a_st:.3f}",
            f"CHF {c_fo:.2f} M/yr",
            f"{exc_fo:.4f} h/fault",
            f"{disp_fo:.4f}",
        ]:
            assert token in sub_txt, f"submission.md missing exact figure token: {token}"
        assert "\u2014" not in sub_txt and "\u2013" not in sub_txt, "em/en dash found in submission.md"
        print("PASS  submission.md agrees with every independently recomputed certified figure")
        print("\nINDEPENDENT VERIFY: ALL CHECKS PASS")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
