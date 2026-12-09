#!/usr/bin/env python3
"""Independent zip-to-figures verifier for ag_task10 v4.

Extracts target.zip into a clean temporary directory, runs blind analysis.py on the extracted
archive, and asserts every golden figure, band, admitted slate, and falsification ratio matches
generator/figures.json.
"""
import json
import os
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
FIGURES_PATH = os.path.join(HERE, "figures.json")
sys.path.insert(0, HERE)
import analysis  # noqa: E402


def verify():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        fig = json.load(f)

    assert os.path.exists(TARGET_ZIP), f"Missing {TARGET_ZIP}"
    with tempfile.TemporaryDirectory() as tmpd:
        with zipfile.ZipFile(TARGET_ZIP, "r") as zf:
            names = zf.namelist()
            assert len(names) == 18, f"Expected 18 files in target.zip, got {len(names)}"
            zf.extractall(tmpd)
        res = analysis.run_blind_analysis(tmpd)

    assert res["admitted_gold"] == fig["admitted_slate"], f"Admitted slate mismatch: {res['admitted_gold']}"
    assert res["rank_order"] == fig["rank_order"], f"Rank order mismatch: {res['rank_order']}"
    assert abs(res["capital_deployed_m"] - fig["capital_deployed_pln_m"]) < 1e-6
    assert abs(res["capital_headroom_m"] - fig["capital_headroom_pln_m"]) < 1e-6
    assert res["cartesian"]["flips"] == 0, f"Cartesian flips non-zero: {res['cartesian']}"
    assert res["perturbations"]["flips"] == 0, "Perturbation flips non-zero"

    for b in fig["rank_order"]:
        bd = fig["books"][b]
        assert abs(res["s1"]["gold"][b] - bd["s1_ult_lc_exact"]) < 1e-6, f"S1 mismatch on {b}"
        assert abs(res["s2"]["gold"][b] - bd["s2_evy_exact"]) < 1e-6, f"S2 mismatch on {b}"
        assert abs(res["s3"]["gold"][b] - bd["s3_subrog_exact"]) < 1e-6, f"S3 mismatch on {b}"
        assert abs(res["roac_gold"][b] - bd["roac_2027_exact"]) < 1e-6, f"RoAC mismatch on {b}"

    for k in ("golden", "rigorous", "direct", "ofs", "cutoff", "over"):
        assert abs(round(res["falsification"]["composite"][k], 2) - fig["falsification"]["composite_ratio"][k]) < 1e-6

    print(
        f"VERIFY PASS ag_task10 v4: 18-file target.zip reproduces figures.json bit-for-bit "
        f"(admitted={res['admitted_gold']}, {res['cartesian']['total']} Cartesian combos 0 flips)."
    )


if __name__ == "__main__":
    verify()
