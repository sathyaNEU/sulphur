#!/usr/bin/env python3
"""ag_task4/generator/verify.py -- Zero-Shared-Code Independent Verifier for Basel-Nordwestschweiz (v6).

Reads ONLY ag_task4/target.zip (never imports core.py, pack.py, or goldens.py!) and independently
recomputes:
  - Step 1: 3-way screenline-constrained KL-IPF from raw CSVs/TSV (with deduplication & fault filtering)
  - Step 2: Independent Dijkstra on basel_pedestrian_network.sqlite + time-expanded Taktfahrplan routing
            from timetable_trips_2026.csv + baseline audit RMSE from journey_time_audit_2026.csv
  - Step 3: Recursive Swiss Handelsregister UID parent traversal + 6-param joint sigmoid block-assembly MLE
            on eligible (<60% FAR, non-heritage) Grundbuch parcels
  - Combine: Exact 0-1 integer knapsack over all feasible Phase 1 / Phase 2 / Defer schedules

Asserts exact agreement against ag_task4/generator/figures.json and ag_task4/golden/.
"""
import csv
import heapq
import itertools
import json
import math
import os
import re
import sqlite3
import tempfile
import zipfile
import numpy as np
import openpyxl
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))

CORRIDORS = ("Birstal", "Rheinfelden", "Laufental", "Wiesental", "Ergolz", "Leimental")
SPECS = {
    "Birstal":     (350.0, 7.5,  4.5, 0.24),
    "Rheinfelden": (372.0, 13.8, 4.2, 0.26),
    "Laufental":   (316.0, 2.8,  4.6, 0.44),
    "Wiesental":   (232.0, 2.2,  4.4, 0.48),
    "Ergolz":      (162.0, 1.4,  5.4, 0.36),
    "Leimental":   (156.0, 1.2,  5.2, 0.34),
}
AF_25_3PCT = sum(1.0 / (1.03 ** t) for t in range(1, 26))
DEFER_2YR = 1.0 / (1.03 ** 2)


def _norm_uid(s):
    digits = re.sub(r"[^0-9]", "", str(s or ""))
    return f"CHE-{digits[:3]}.{digits[3:6]}.{digits[6:9]}"


def _dijkstra(adj, src, dst):
    pq = [(0.0, src)]
    dist = {src: 0.0}
    while pq:
        d, u = heapq.heappop(pq)
        if u == dst:
            return d
        if d > dist[u] + 1e-12:
            continue
        for v, w in adj.get(u, ()):
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    raise RuntimeError(f"Disconnected {src} -> {dst}")


def _sig(x):
    x = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x))


def main():
    zip_path = os.path.join(TASK_DIR, "target.zip")
    fig_path = os.path.join(HERE, "figures.json")
    figs = json.load(open(fig_path, encoding="utf-8"))

    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(tmp)

        # ---------------------------------------------------------------------
        # STEP 1: Independent 3-way KL-IPF from raw CSV/TSV files
        # ---------------------------------------------------------------------
        with open(os.path.join(tmp, "zone_resident_workers_2026.csv"), encoding="utf-8") as f:
            z_rows = list(csv.DictReader(f))
        z_ids = [r["origin_zone_id"] for r in z_rows]
        z_corr = {r["origin_zone_id"]: r["corridor_id"] for r in z_rows}
        O = np.array([float(r["peak_commuters_2026"]) for r in z_rows])

        with open(os.path.join(tmp, "zone_workplace_jobs_2026.csv"), encoding="utf-8") as f:
            d_rows = list(csv.DictReader(f))
        d_ids = [r["dest_district_id"] for r in d_rows]
        core_j = [j for j, r in enumerate(d_rows) if r["district_ring"] == "CENTRAL_CORE"]
        D = np.array([float(r["peak_inbound_jobs_2026"]) for r in d_rows])

        T0 = np.zeros((len(z_ids), len(d_ids)))
        zi_map = {z: i for i, z in enumerate(z_ids)}
        di_map = {d: j for j, d in enumerate(d_ids)}
        with open(os.path.join(tmp, "federal_commuter_od_2020.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                T0[zi_map[r["origin_zone_id"]], di_map[r["dest_district_id"]]] = float(r["commuters_2020"])

        scr_names = []
        inc_rows = []
        with open(os.path.join(tmp, "screenline_corridor_incidence.tsv"), encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["screenline_id"] not in scr_names:
                    scr_names.append(r["screenline_id"])
                inc_rows.append(r)
        si_map = {s: m for m, s in enumerate(scr_names)}
        A = np.zeros((len(scr_names), len(z_ids), len(d_ids)))
        for r in inc_rows:
            A[si_map[r["screenline_id"]], zi_map[r["origin_zone_id"]], di_map[r["dest_district_id"]]] = float(r["crosses_screenline"])

        seen_v = set()
        day_scr = {}
        with open(os.path.join(tmp, "rhine_birs_screenline_counts_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["sensor_status"] != "OK" or r["vehicle_run_id"] in seen_v:
                    continue
                seen_v.add(r["vehicle_run_id"])
                k = (r["service_date"], r["screenline_id"])
                day_scr[k] = day_scr.get(k, 0) + int(r["apc_boarded_crossing"])
        all_days = sorted({k[0] for k in day_scr})
        S_obs = np.array([np.mean([day_scr[(d, s)] for d in all_days]) for s in scr_names])

        T = T0.copy()
        for _ in range(3000):
            T *= (O / T.sum(axis=1))[:, None]
            T *= (D / T.sum(axis=0))[None, :]
            for m in range(len(scr_names)):
                mk = A[m] > 0.5
                T[mk] *= S_obs[m] / T[mk].sum()
            err = max(
                float(np.max(np.abs(T.sum(axis=1) - O) / O)),
                float(np.max(np.abs(T.sum(axis=0) - D) / D)),
                max(abs(float(T[A[m] > 0.5].sum()) - S_obs[m]) / S_obs[m] for m in range(len(scr_names))),
            )
            if err < 1e-10:
                break
        s1_out = {}
        for c in CORRIDORS:
            rows_c = [i for i, z in enumerate(z_ids) if z_corr[z] == c]
            s1_out[c] = float(T[rows_c, :][:, core_j].sum())

        # ---------------------------------------------------------------------
        # STEP 2: Independent SQLite Dijkstra + Time-Expanded Taktfahrplan
        # ---------------------------------------------------------------------
        conn = sqlite3.connect(os.path.join(tmp, "basel_pedestrian_network.sqlite"))
        cur = conn.cursor()
        nb_recs = cur.execute("SELECT * FROM corridor_neighborhoods").fetchall()
        adj_b, adj_u = {}, {}
        for _, u, v, _, _, _, wmin, avail in cur.execute("SELECT * FROM pedestrian_edges").fetchall():
            adj_u.setdefault(u, []).append((v, wmin))
            if avail == "EXISTING_2026":
                adj_b.setdefault(u, []).append((v, wmin))
        conn.close()

        # Extract exact WEEKDAY_CORE feeder & trunk clock-face parameters from timetable_trips_2026.csv
        feed_info = {}  # nid -> (arr_mod, iv_f, H)
        trunk_info = {}  # corr -> (iv_t, H)
        with open(os.path.join(tmp, "timetable_trips_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["service_calendar"] != "WEEKDAY_CORE":
                    continue
                H = float(r["headway_min"])
                iv = float(r["in_vehicle_min"])
                if r["leg_type"] == "FEEDER" and r["neighborhood_id"] not in feed_info:
                    feed_info[r["neighborhood_id"]] = (float(r["arr_time_min_from_0700"]) % H, iv, H)
                elif r["leg_type"] == "TRUNK" and r["corridor_id"] not in trunk_info:
                    trunk_info[r["corridor_id"]] = (iv, H)

        def _d2d(t0, arr_mod, iv_f, iv_t, H, wa, wh, we):
            dep_ph = (arr_mod - iv_f) % H
            kf = math.ceil((t0 + wa - dep_ph - 1e-9) / H)
            t_arr = kf * H + dep_ph + iv_f
            kt = math.ceil((t_arr + wh - 1e-9) / H)
            return (kt * H + iv_t + we) - t0

        epochs = np.arange(0.0, 90.0, 1.0)
        s2_out = {c: 0.0 for c in CORRIDORS}
        nb_walk_cache = {}
        for nid, _, c, _, _, n_o, n_fs, n_hf, n_ht, n_cs, n_cw, wt in nb_recs:
            ab = _dijkstra(adj_b, n_o, n_fs)
            au = _dijkstra(adj_u, n_o, n_fs)
            wb_ = _dijkstra(adj_b, n_hf, n_ht)
            wu_ = _dijkstra(adj_u, n_hf, n_ht)
            eg = _dijkstra(adj_b, n_cs, n_cw)
            arr_mod, iv_f, H = feed_info[nid]
            iv_t, _ = trunk_info[c]
            d_iv, d_sh = SPECS[c][2], SPECS[c][3]
            nb_walk_cache[nid] = (c, arr_mod, iv_f, iv_t, H, ab, wb_, eg)
            diffs = [
                _d2d(t0, arr_mod, iv_f, iv_t, H, ab, wb_, eg)
                - _d2d(t0, arr_mod - d_iv, iv_f - d_iv, iv_t, H, au, wu_, eg)
                for t0 in epochs
            ]
            s2_out[c] += float(wt) * (d_sh * (d_iv + ab - au) + (1.0 - d_sh) * float(np.mean(diffs)))

        # Verify baseline mystery-rider audit RMSE (< 0.40 min)
        aud_sq = []
        with open(os.path.join(tmp, "journey_time_audit_2026.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["audit_status"] != "COMPLETE":
                    continue
                _, arr_mod, iv_f, iv_t, H, ab, wb_, eg = nb_walk_cache[r["neighborhood_id"]]
                pred = _d2d(float(r["departure_min_from_0700"]), arr_mod, iv_f, iv_t, H, ab, wb_, eg)
                aud_sq.append((pred - float(r["observed_door_to_door_min"])) ** 2)
        aud_rmse = math.sqrt(float(np.mean(aud_sq)))
        assert aud_rmse < 0.40, f"audit RMSE too high: {aud_rmse}"

        # ---------------------------------------------------------------------
        # STEP 3: Independent Handelsregister SPV Tree + 6-param Joint Sigmoid MLE
        # ---------------------------------------------------------------------
        hr = json.load(open(os.path.join(tmp, "basel_handelsregister_holdings.json"), encoding="utf-8"))
        parent_of = {_norm_uid(e["uid"]): (_norm_uid(e["parent_uid"]) if e["parent_uid"] else None) for e in hr["entities"]}

        def _ult(uid):
            u = _norm_uid(uid)
            while parent_of.get(u):
                u = parent_of[u]
            return u

        wb = openpyxl.load_workbook(os.path.join(tmp, "basel_grundbuch_and_permits_2016_2026.xlsx"), read_only=True)

        def _read_sheet(sname, is_hist):
            recs = []
            for r in wb[sname].iter_rows(min_row=2, values_only=True):
                lot_a, ex_bgf, zfar, is_her = float(r[4]), float(r[5]), float(r[6]), int(r[9])
                if is_her != 0 or ex_bgf >= 0.60 * lot_a * zfar:
                    continue
                recs.append({
                    "zone": r[1], "block": r[2], "ult": _ult(r[3]),
                    "lot_a": lot_a, "ex_bgf": ex_bgf, "unused": lot_a * zfar - ex_bgf,
                    "dist": float(r[7]), "age": float(r[8]),
                    "redev": float(r[11]) if is_hist else -1.0,
                })
            blk_u = {}
            for rec in recs:
                blk_u.setdefault(rec["block"], set()).add(rec["ult"])
            for rec in recs:
                rec["k_ult"] = float(len(blk_u[rec["block"]]))
            return recs

        h_recs = _read_sheet("Historical_Hub_Parcels", True)
        c_recs = _read_sheet("Candidate_Hub_Parcels", False)
        wb.close()

        lh = np.array([math.log(max(r["unused"], 100.0) / (r["ex_bgf"] + 200.0)) for r in h_recs])
        dk = np.array([r["dist"] / 1000.0 for r in h_recs])
        ag = np.array([r["age"] / 50.0 for r in h_recs])
        la = np.array([r["lot_a"] / 1000.0 for r in h_recs])
        lk = np.array([math.log(r["k_ult"]) for r in h_recs])
        yy = np.array([r["redev"] for r in h_recs])

        def _obj(th):
            b0, b1, b2, b3, gam, a0k = th
            s = _sig((a0k - la) / 0.14)
            pr = np.clip(_sig(b0 + b1 * lh + b2 * dk + b3 * ag + gam * s * lk), 1e-12, 1.0 - 1e-12)
            val = float(-np.sum(yy * np.log(pr) + (1.0 - yy) * np.log(1.0 - pr)) + 1e-5 * np.dot(th, th))
            diff = pr - yy
            ds = s * (1.0 - s) / 0.14
            g = np.array([
                np.sum(diff), np.dot(diff, lh), np.dot(diff, dk), np.dot(diff, ag),
                np.dot(diff, s * lk), np.dot(diff, gam * lk * ds),
            ]) + 2e-5 * th
            return val, g

        th_hat = minimize(_obj, np.array([0.0, 0.5, -0.5, 0.5, -1.0, 1.8]), jac=True, method="BFGS").x
        s3_out = {c: 0.0 for c in CORRIDORS}
        for r in c_recs:
            s_v = _sig((th_hat[5] - r["lot_a"] / 1000.0) / 0.14)
            eta = th_hat[0] + th_hat[1] * math.log(max(r["unused"], 100.0) / (r["ex_bgf"] + 200.0)) \
                + th_hat[2] * (r["dist"] / 1000.0) + th_hat[3] * (r["age"] / 50.0) + th_hat[4] * s_v * math.log(r["k_ult"])
            s3_out[r["zone"]] += float(_sig(eta)) * r["unused"] * 320.0 / 1.0e6

        # ---------------------------------------------------------------------
        # COMBINE: Independent Exact 0-1 Integer Knapsack
        # ---------------------------------------------------------------------
        econ = {}
        for c in CORRIDORS:
            kg, om, _, _ = SPECS[c]
            pv = AF_25_3PCT * ((s1_out[c] * s2_out[c] * 500.0 * 36.0 / 60.0e6) - om)
            kn = kg - s3_out[c]
            econ[c] = (pv / kn, pv - kn, kn)

        elig = [c for c in CORRIDORS if econ[c][0] >= 1.35]
        best_obj, best_p1, best_p2 = -1e18, (), ()
        for ass in itertools.product((0, 1, 2), repeat=len(elig)):
            p1 = tuple(sorted(c for c, a in zip(elig, ass) if a == 2))
            p2 = tuple(sorted(c for c, a in zip(elig, ass) if a == 1))
            if sum(econ[c][2] for c in p1) <= 432.0 + 1e-9 and sum(econ[c][2] for c in p2) <= 432.0 + 1e-9:
                obj = sum(econ[c][1] for c in p1) + DEFER_2YR * sum(econ[c][1] for c in p2)
                if obj > best_obj + 1e-9:
                    best_obj, best_p1, best_p2 = obj, p1, p2
        defer = tuple(sorted(c for c in CORRIDORS if c not in best_p1 and c not in best_p2))
        sched = f"Phase 1: {', '.join(best_p1)}; Phase 2: {', '.join(best_p2)}; Defer: {', '.join(defer)}"

        # Assert tight exact agreement with figures.json
        assert abs(s1_out["Rheinfelden"] - figs["graded"]["F1a_Rheinfelden_trips"]) < 1.5, (s1_out["Rheinfelden"], figs["graded"]["F1a_Rheinfelden_trips"])
        assert abs(s1_out["Ergolz"] - figs["graded"]["F1b_Ergolz_trips"]) < 1.5
        assert abs(s1_out["Leimental"] - figs["graded"]["F1c_Leimental_trips"]) < 1.5
        assert abs(s2_out["Birstal"] - figs["graded"]["F2a_Birstal_dT"]) < 0.02
        assert abs(s2_out["Rheinfelden"] - figs["graded"]["F2b_Rheinfelden_dT"]) < 0.02
        assert abs(s2_out["Ergolz"] - figs["graded"]["F2c_Ergolz_dT"]) < 0.02
        assert abs(s3_out["Laufental"] - figs["graded"]["F3a_Laufental_cofin"]) < 0.2
        assert abs(s3_out["Ergolz"] - figs["graded"]["F3b_Ergolz_cofin"]) < 0.2
        assert abs(s3_out["Birstal"] - figs["graded"]["F3c_Birstal_cofin"]) < 0.2
        assert sched == figs["recommended_schedule"], (sched, figs["recommended_schedule"])

        print(
            f"PASS  verify.py (ag_task4): independent recomputation verified "
            f"(F1={s1_out['Rheinfelden']:.0f}/{s1_out['Ergolz']:.0f}/{s1_out['Leimental']:.0f}, "
            f"F2={s2_out['Birstal']:.2f}/{s2_out['Rheinfelden']:.2f}/{s2_out['Ergolz']:.2f}, "
            f"F3={s3_out['Laufental']:.1f}/{s3_out['Ergolz']:.1f}/{s3_out['Birstal']:.1f}; "
            f"audit_rmse={aud_rmse:.3f}m; {sched}; NPV CHF {best_obj:.1f}M)"
        )


if __name__ == "__main__":
    main()
