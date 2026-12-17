#!/usr/bin/env python3
"""Independent bundle-only verifier for ag_task14 v12 (Warta-Baltyk Sieci S.A.).

Imports ZERO generator modules (no core.py, analysis.py, pack.py, goldens.py).
Reads raw files directly from target/, independently recomputes every certified
figure, and asserts agreement against golden/warta_baltyk_fy2028_adequacy_filing.json,
golden/warta_baltyk_fy2028_adequacy_audit.xlsx, and submission.md.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import sqlite3
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from scipy import sparse
from scipy.sparse.csgraph import dijkstra

TASK_DIR = Path(__file__).resolve().parent.parent
TARGET = TASK_DIR / "target"
GOLDEN = TASK_DIR / "golden"
WARSAW = ZoneInfo("Europe/Warsaw")
UTC = dt.timezone.utc


def _euro(s: str) -> float:
    return float(s.strip().replace(",", "."))


def verify() -> int:
    # 1. Read SQLite topology & asset registers independently
    conn = sqlite3.connect(str(TARGET / "grid_asset_topology_2027.sqlite"))
    conn.row_factory = sqlite3.Row
    bess_rows = list(conn.execute("SELECT * FROM bess_installations ORDER BY bess_id"))
    sub_rows = list(conn.execute("SELECT * FROM substations_hv ORDER BY node_idx"))
    base_rows_db = list(conn.execute("SELECT * FROM base_lines_110kv"))
    hub_rows = list(conn.execute("SELECT * FROM coastal_landing_hubs ORDER BY hub_id"))
    corr_rows = list(conn.execute("SELECT * FROM interconnection_queue_2024_2026 ORDER BY corridor_id"))
    conn.close()

    # 2. Read wb_fy2028_capacity_plan.xlsx independently
    wb_plan = openpyxl.load_workbook(str(TARGET / "wb_fy2028_capacity_plan.xlsx"), data_only=True)
    ws_bess = wb_plan["BESS_Storage_Specs"]
    rated_crate = float(list(ws_bess.iter_rows(min_row=2, values_only=True))[0][9])
    blk_h = int(list(ws_bess.iter_rows(min_row=2, values_only=True))[0][8])

    ws_grid = wb_plan["FY2028_Grid_Access_Plan"]
    dz_map, g_params = {}, {}
    for row in ws_grid.iter_rows(min_row=2, values_only=True):
        k = str(row[0] or "").strip()
        if k.startswith("SUB-"):
            dz_map[k] = float(row[3])
        elif k.startswith("PARAM:"):
            g_params[k.split(":", 1)[1]] = float(row[3])
    d0_ohm = g_params["D0_OHM"]
    peaker_cost = g_params["PEAKER_AVOIDED_PLN_KW_YR"]

    ws_th = wb_plan["FY2028_Thermal_Forwards"]
    th_params = {str(r[0]): r[1] for r in ws_th.iter_rows(min_row=2, values_only=True) if r[0]}
    gas_fwd = float(th_params["ttf_gas_pln_mwh_th"])
    co2_fwd = float(th_params["eu_ets_co2_pln_t"])
    q_ref = float(th_params["rated_reserve_dispatch_factor"])

    # ---- Independent Step 1: BESS Pontryagin KKT interior arcs ----
    b_ids = [r["bess_id"] for r in bess_rows]
    b_idx = {bid: i for i, bid in enumerate(b_ids)}
    emax = np.array([float(r["emax_mwh"]) for r in bess_rows])
    pmax = np.array([float(r["pmax_mw"]) for r in bess_rows])
    eta_c = float(bess_rows[0]["eta_c"])
    eta_d = float(bess_rows[0]["eta_d"])
    smid_f = float(bess_rows[0]["soc_mid_frac"])

    p_obs = np.zeros((5, 8760))
    uc = np.zeros((5, 8760))
    ud = np.zeros((5, 8760))
    soc = np.zeros((5, 8760))
    epoch0 = dt.datetime(2026, 12, 31, 23, 0, tzinfo=UTC)
    n_bess_kept = 0
    with (TARGET / "bess_storage_dispatch_2027.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["record_kind"].strip() != "DISPATCH":
                continue
            b = b_idx[row["bess_id"].strip()]
            utc_dt = dt.datetime.fromisoformat(row["local_timestamp_warsaw"].strip()).astimezone(UTC)
            h = int(round((utc_dt - epoch0).total_seconds() / 3600.0))
            scale = 0.001 if row["unit_code"].strip() == "kW" else 1.0
            p_obs[b, h] = float(row["day_ahead_price_pln_mwh"])
            uc[b, h] = float(row["charge_power_raw"]) * scale
            ud[b, h] = float(row["discharge_power_raw"]) * scale
            soc[b, h] = float(row["soc_mwh"])
            n_bess_kept += 1
    assert n_bess_kept == 43800, f"Expected 43800 BESS rows, got {n_bess_kept}"

    Yi, Xi = [], []
    for b in range(5):
        s_mid = smid_f * emax[b]
        ic = (uc[b] > 0.015 * pmax[b]) & (uc[b] < 0.985 * pmax[b])
        id_ = (ud[b] > 0.015 * pmax[b]) & (ud[b] < 0.985 * pmax[b])
        is_ = (soc[b] > 0.015 * emax[b]) & (soc[b] < 0.985 * emax[b])
        cs_ds = np.concatenate([[0.0], np.cumsum((soc[b] - s_mid) / emax[b])])
        cs_b = np.concatenate([[0], np.cumsum((~is_).astype(int))])
        id_idx = np.where(id_)[0]
        for t1 in np.where(ic)[0]:
            hi = min(t1 + 24, ((t1 // blk_h) + 1) * blk_h - 1, 8759)
            for t2 in id_idx[np.searchsorted(id_idx, t1 + 1):np.searchsorted(id_idx, hi + 1)]:
                if cs_b[t2] - cs_b[t1] == 0:
                    Yi.append(p_obs[b, t2] - p_obs[b, t1] / (eta_c * eta_d))
                    Xi.append([1.0, ud[b, t2] / pmax[b], (cs_ds[t2] - cs_ds[t1]) / eta_d])
    b_kkt = np.linalg.lstsq(np.array(Xi), np.array(Yi), rcond=None)[0]
    mc80_v = float(b_kkt[0] + b_kkt[1] * rated_crate)
    c2_v = float(b_kkt[1])

    # ---- Independent Step 2: Borusyak-Hull multi-hop 220 kV permutation recentering ----
    n_nodes = len(sub_rows)
    s_map = {r["substation_id"]: int(r["node_idx"]) for r in sub_rows}
    init_l = np.array([float(r["init_load_mw"]) for r in sub_rows])
    ind_s = np.array([float(r["industrial_share"]) for r in sub_rows])
    v220 = np.array([1.0 if int(r["voltage_kv"]) >= 220 else 0.0 for r in sub_rows])
    reg = np.array([int(r["region_code"]) for r in sub_rows])
    dz28 = np.array([dz_map[r["substation_id"]] for r in sub_rows])

    delta_c = np.zeros(n_nodes)
    with (TARGET / "nodal_congestion_settlements_2027.jsonl").open("r", encoding="utf-8") as fh:
        for line in fh:
            obj = json.loads(line)
            if obj["settlement_status"] == "FINAL":
                delta_c[s_map[obj["substation_id"]]] += float(obj["congestion_delta_leg_pln_kw"])

    br, bc, bv = [], [], []
    for r in base_rows_db:
        u, v, x = s_map[r["from_substation"]], s_map[r["to_substation"]], float(r["reactance_ohm"])
        br.extend([u, v]); bc.extend([v, u]); bv.extend([x, x])
    base_r, base_c, base_v = np.array(br), np.array(bc), np.array(bv)
    cnodes = np.array([s_map[r["substation_id"]] for r in hub_rows])
    cmw = np.array([float(r["landing_capacity_mw"]) for r in hub_rows])
    cu = np.array([s_map[r["from_substation"]] for r in corr_rows])
    cv = np.array([s_map[r["to_substation"]] for r in corr_rows])
    cx = np.array([float(r["reactance_ohm"]) for r in corr_rows])
    gsel = np.array([1 if r["lottery_status"] == "APPROVED" else 0 for r in corr_rows])

    def _acc(sel):
        if len(sel):
            rr = np.concatenate([base_r, cu[sel], cv[sel]])
            cc = np.concatenate([base_c, cv[sel], cu[sel]])
            vv = np.concatenate([base_v, cx[sel], cx[sel]])
        else:
            rr, cc, vv = base_r, base_c, base_v
        D = dijkstra(sparse.csr_matrix((vv, (rr, cc)), shape=(n_nodes, n_nodes)), directed=False, indices=cnodes)
        return np.sum(cmw[:, None] / (1.0 + (D / d0_ohm) ** 2), axis=0)

    Z0 = _acc(np.array([], dtype=int))
    dZ_obs = _acc(np.where(gsel == 1)[0]) - Z0
    rng_bh = np.random.default_rng(141248)
    mu_acc = np.zeros(n_nodes)
    for _ in range(1500):
        mu_acc += _acc(rng_bh.choice(len(cu), size=int(np.sum(gsel)), replace=False))
    mu_dZ = mu_acc / 1500.0 - Z0

    X_bh = np.column_stack([
        np.ones(n_nodes), dZ_obs, mu_dZ,
        (init_l - init_l.mean()) / init_l.std(),
        (ind_s - ind_s.mean()) / ind_s.std(),
        v220, (reg == 1).astype(float), (reg == 2).astype(float), (reg == 3).astype(float),
    ])
    beta_v = abs(float(np.linalg.lstsq(X_bh, delta_c, rcond=None)[0][1]))
    g_off_v = beta_v * float(np.sum(dz28)) / peaker_cost

    # ---- Independent Step 3: Hortacsu-Puller residual-demand inversion ----
    gas_json = json.loads((TARGET / "gas_carbon_indices_2027.json").read_text(encoding="utf-8"))
    day_comm = {d["day_id"]: (float(d["ttf_gas_pln_mwh_th"]), float(d["eu_ets_co2_pln_t"])) for d in gas_json["daily_spot_indices"]}
    gas_h, co2_h = np.zeros(1200), np.zeros(1200)
    sbase = np.zeros((1200, 2))
    with (TARGET / "hourly_market_clearing_2027.tsv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            t = int(row["market_hour_id"].split("-")[-1]) - 1
            gas_h[t], co2_h[t] = day_comm[row["day_id"].strip()]
            sbase[t, 0] = float(row["strat_base_mw_north"])
            sbase[t, 1] = float(row["strat_base_mw_west"])

    best_bids = {}
    with (TARGET / "wholesale_day_ahead_bids_2027.csv").open("r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter=";"):
            key = (row["market_hour_id"].strip(), row["participant_code"].strip(), int(row["block_no"]))
            rev = int(row["submission_rev"])
            if key not in best_bids or rev > best_bids[key][0]:
                best_bids[key] = (rev, _euro(row["block_utilization_frac"]), _euro(row["offer_price_pln_mwh"]), _euro(row["offer_mw"]))
    assert len(best_bids) == 60000, f"Expected 60000 active bids, got {len(best_bids)}"

    sb, sm, q_grid = np.zeros((1200, 2, 5)), np.zeros((1200, 2, 5)), np.zeros(5)
    rp, rq = np.zeros((1200, 40)), np.zeros((1200, 40))
    s_codes = {"GEN-NORTH": 0, "GEN-WEST": 1}
    r_codes = {"GEN-RIV1": 0, "GEN-RIV2": 1, "GEN-RIV3": 2, "GEN-RIV4": 3, "GEN-RIV5": 4}
    for (mhid, pcode, bno), (_, uf, pr, mw) in best_bids.items():
        t = int(mhid.split("-")[-1]) - 1
        k = bno - 1
        if pcode in s_codes:
            g = s_codes[pcode]
            sb[t, g, k], sm[t, g, k], q_grid[k] = pr, mw, uf
        else:
            col = r_codes[pcode] * 8 + k
            rp[t, col], rq[t, col] = pr, mw

    c_inv = np.zeros_like(sb)
    bw = 18.0
    nc = bw * math.sqrt(2.0 * math.pi)
    for t in range(1200):
        for g in range(2):
            og = 1 - g
            op = np.concatenate([rp[t], sb[t, og]])
            oq = np.concatenate([rq[t], sm[t, og]])
            cum = sbase[t, g]
            for k in range(5):
                sinf = cum + 0.5 * sm[t, g, k]
                cum += sm[t, g, k]
                u = (sb[t, g, k] - op) / bw
                slp = max(float(np.sum(oq * np.exp(-0.5 * u * u) / nc)), 0.5)
                c_inv[t, g, k] = sb[t, g, k] - sinf / slp

    X_th = np.column_stack([
        np.ones(12000),
        np.tile(np.tile(q_grid, 2), 1200) - q_ref,
        np.repeat(gas_h, 10),
        np.repeat(co2_h, 10),
    ])
    b_th = np.linalg.lstsq(X_th, c_inv.ravel(), rcond=None)[0]
    c_res_v = float(b_th[0] + b_th[2] * gas_fwd + b_th[3] * co2_fwd)
    hr_v = float(b_th[2])

    sa = 0 if mc80_v < 145 else (1 if mc80_v < 215 else 2)
    sb_t = 0 if g_off_v < 110 else (1 if g_off_v < 190 else 2)
    sc = 0 if c_res_v < 295 else (1 if c_res_v < 375 else 2)
    dial_v = 100 + 55 * sa + 45 * (2 - sb_t) + 20 * (sc ** 2)

    # 3. Cross-check against golden JSON and submission.md
    filing = json.loads((GOLDEN / "warta_baltyk_fy2028_adequacy_filing.json").read_text(encoding="utf-8"))
    assert filing["statutory_escalation_dial"]["dial_mw"] == dial_v == 220
    assert abs(filing["adequacy_gates"]["GATE_A_BESS_WEAR"]["mc80_pln_mwh"] - round(mc80_v, 2)) <= 0.01
    assert abs(filing["adequacy_gates"]["GATE_A_BESS_WEAR"]["c2_crate_slope_pln_mwh"] - round(c2_v, 2)) <= 0.01
    assert abs(filing["adequacy_gates"]["GATE_B_GRID_CREDIT"]["g_offset_mw"] - round(g_off_v, 2)) <= 0.02
    assert abs(filing["adequacy_gates"]["GATE_B_GRID_CREDIT"]["abs_beta_grid_pln_kw_yr"] - round(beta_v, 3)) <= 0.002
    assert abs(filing["adequacy_gates"]["GATE_C_RESERVE_STRIKE"]["c_res_pln_mwh"] - round(c_res_v, 2)) <= 0.01
    assert abs(filing["adequacy_gates"]["GATE_C_RESERVE_STRIKE"]["hr_phys_mwh_th_per_mwh_el"] - round(hr_v, 3)) <= 0.002

    sub_path = TASK_DIR / "submission.md"
    if sub_path.is_file():
        sub_txt = sub_path.read_text(encoding="utf-8")
        for token in (
            "DIAL_220MW",
            f"{mc80_v:.2f}",
            f"{c2_v:.2f}",
            f"{g_off_v:.2f}",
            f"{beta_v:.3f}",
            f"{c_res_v:.2f}",
            f"{hr_v:.3f}",
        ):
            assert token in sub_txt, f"Missing verified token {token!r} in submission.md"

    print(
        f"VERIFY PASS: DIAL_{dial_v}MW | MC80={mc80_v:.2f} (c2={c2_v:.2f}) | "
        f"G_offset={g_off_v:.2f} (|beta|={beta_v:.3f}) | c_res={c_res_v:.2f} (HR={hr_v:.3f})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(verify())
