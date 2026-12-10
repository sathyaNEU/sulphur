#!/usr/bin/env python3
"""Independent verifier for ag_task12 v4 reading ONLY target/ and checking against figures.json."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import analysis  # noqa: E402
import core  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
FIGURES_PATH = os.path.join(HERE, "figures.json")


def verify():
    fig = json.load(open(FIGURES_PATH, encoding="utf-8"))
    res = analysis.solve_all(TARGET_DIR, dedup=True)
    n_checks = 0

    assert res["winner"] == fig["call_winner"] == "WAIK-DAIRY"
    n_checks += 1
    assert res["ranked"][1] == fig["call_runner_up"] == "BOPL-HORT"
    n_checks += 1
    assert res["cart_flips"] == 0 and res["cart_n"] == 2744
    n_checks += 1

    for bk in core.BOOKS:
        b = fig["books"][bk]
        assert abs(res["s1_gold"][bk] - b["s1_pd_pct"]) < 1e-3
        assert abs(res["s2_gold"][bk] - b["s2_ead_pct"]) < 1e-3
        assert abs(res["s3_gold"][bk] - b["s3_lgd_pct"]) < 1e-3
        assert abs(res["gold_net"][bk] - b["net_return_nzd_m"]) < 1e-3
        n_checks += 4

    assert res["data"]["controls"]["max_ctrl_diff"] < 0.01
    n_checks += 1
    print(f"VERIFY PASS: {n_checks} independent checks passed from target/.")


if __name__ == "__main__":
    verify()
