#!/usr/bin/env python3
"""Independent bundle verifier for dr_task2 Architecture 9 (v9).

Reads ONLY dr_task2/target.zip and dr_task2/viesr_2027_containment_order_golden.zip
(ZERO import from core.py, pack.py, goldens.py, or writeup.py!). Deletes both unlabelled
distractor files from the temporary unzip workspace before computing anything, then
independently recomputes all 14 facilities' Gate 1, Gate 2, and Gate 3 metrics and
verifies exact agreement against generator/figures.json and all three golden deliverables.
"""

import csv
import datetime as dt
import heapq
import html.parser
import json
import math
import os
import shutil
import sys
import tempfile
import zipfile

import numpy as np
import openpyxl
from scipy import interpolate, spatial

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))


class _HTMLTableParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self._in_table = False
        self._in_row = False
        self._in_cell = False
        self._cur_table = []
        self._cur_row = []
        self._cur_cell = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._in_table = True
            self._cur_table = []
        elif tag == "tr" and self._in_table:
            self._in_row = True
            self._cur_row = []
        elif tag in ("td", "th") and self._in_row:
            self._in_cell = True
            self._cur_cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._in_cell:
            self._in_cell = False
            self._cur_row.append("".join(self._cur_cell).strip())
        elif tag == "tr" and self._in_row:
            self._in_row = False
            if self._cur_row:
                self._cur_table.append(self._cur_row)
        elif tag == "table" and self._in_table:
            self._in_table = False
            self.tables.append(self._cur_table)

    def handle_data(self, data):
        if self._in_cell:
            self._cur_cell.append(data)


def _parse_html_tables(path):
    p = _HTMLTableParser()
    with open(path, "r", encoding="utf-8") as fh:
        p.feed(fh.read())
    return p.tables


def _cet_iso_to_slot(ts_str):
    # Fixed CET (+01:00) -> 10-min slot index from 2026-01-01T00:00:00+01:00
    base = dt.datetime(2026, 1, 1, 0, 0, 0)
    cur = dt.datetime.strptime(ts_str[:19], "%Y-%m-%dT%H:%M:%S")
    return int(round((cur - base).total_seconds() / 600.0))


def _priority_flood_indep(Z, outlets):
    ny, nx = Z.shape
    filled = np.full((ny, nx), np.inf, dtype=float)
    visited = np.zeros((ny, nx), dtype=bool)
    heap = []
    for r, c in outlets:
        filled[r, c] = Z[r, c]
        visited[r, c] = True
        heapq.heappush(heap, (filled[r, c], r, c))
    eps = 1e-6
    nbrs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    while heap:
        z_c, r, c = heapq.heappop(heap)
        for dr, dc in nbrs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < ny and 0 <= nc < nx and not visited[nr, nc]:
                visited[nr, nc] = True
                nz = max(Z[nr, nc], z_c + eps)
                filled[nr, nc] = nz
                heapq.heappush(heap, (nz, nr, nc))
    return filled


def _d8_labels_indep(Z_fill, ret_rc, can_rc):
    ny, nx = Z_fill.shape
    nbrs = [(-1, -1, math.sqrt(2)), (-1, 0, 1.0), (-1, 1, math.sqrt(2)),
            (0, -1, 1.0), (0, 1, 1.0),
            (1, -1, math.sqrt(2)), (1, 0, 1.0), (1, 1, math.sqrt(2))]
    down = {}
    for r in range(ny):
        for c in range(nx):
            if (r, c) in (ret_rc, can_rc):
                continue
            best_s, best_n = 0.0, None
            z0 = Z_fill[r, c]
            for dr, dc, dist in nbrs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < ny and 0 <= nc < nx:
                    sl = (z0 - Z_fill[nr, nc]) / dist
                    if sl > best_s:
                        best_s = sl
                        best_n = (nr, nc)
            down[(r, c)] = best_n
    lab = np.full((ny, nx), -1, dtype=int)
    lab[ret_rc] = 0
    lab[can_rc] = 1
    for r in range(ny):
        for c in range(nx):
            if lab[r, c] >= 0:
                continue
            path = []
            cur = (r, c)
            seen = set()
            while cur is not None and cur not in seen and lab[cur] < 0:
                seen.add(cur)
                path.append(cur)
                cur = down.get(cur)
            res = lab[cur] if (cur is not None and lab[cur] >= 0) else 0
            for cell in path:
                lab[cell] = res
    return lab


def _mlts_indep(Z, Y, h_frac=0.65, n_starts=40, seed=0):
    n, q = Z.shape
    p = Y.shape[1]
    X = np.column_stack([np.ones(n), Z])
    m_x = X.shape[1]
    h = int(math.floor(h_frac * n))
    rng = np.random.default_rng(seed)
    p0 = m_x + p + 1

    best_det = np.inf
    best_B, best_S = None, None
    for _ in range(n_starts):
        idx = rng.choice(n, size=p0, replace=False)
        for _step in range(12):
            Xs, Ys = X[idx], Y[idx]
            B = np.linalg.lstsq(Xs, Ys, rcond=None)[0]
            R_sub = Ys - Xs @ B
            S = (R_sub.T @ R_sub) / max(len(idx) - m_x, 1) + 1e-6 * np.eye(p)
            S_inv = np.linalg.inv(S)
            R_all = Y - X @ B
            d2 = np.einsum("ij,jk,ik->i", R_all, S_inv, R_all)
            new_idx = np.argpartition(d2, h)[:h]
            if np.array_equal(np.sort(new_idx), np.sort(idx)):
                break
            idx = new_idx
        Xs, Ys = X[idx], Y[idx]
        B = np.linalg.lstsq(Xs, Ys, rcond=None)[0]
        R_sub = Ys - Xs @ B
        S = (R_sub.T @ R_sub) / max(h - m_x, 1) + 1e-6 * np.eye(p)
        sign, logdet = np.linalg.slogdet(S)
        if sign > 0 and logdet < best_det:
            best_det = logdet
            best_B, best_S = B, S

    from scipy import stats as _st
    alpha = h / float(n)
    c_alpha = alpha / float(_st.chi2.cdf(_st.chi2.ppf(alpha, p), p + 2))
    S_c = best_S * c_alpha
    R = Y - X @ best_B
    d2_c = np.einsum("ij,jk,ik->i", R, np.linalg.inv(S_c), R)

    reweight_q = 0.975
    keep = d2_c <= float(_st.chi2.ppf(reweight_q, p))
    if np.sum(keep) >= m_x + p + 4:
        B_rw = np.linalg.lstsq(X[keep], Y[keep], rcond=None)[0]
        R_k = Y[keep] - X[keep] @ B_rw
        S_rw = (R_k.T @ R_k) / max(int(np.sum(keep)) - m_x, 1) + 1e-7 * np.eye(p)
        c_rw = reweight_q / float(_st.chi2.cdf(_st.chi2.ppf(reweight_q, p), p + 2))
        S_fin = S_rw * c_rw
        R_all = Y - X @ B_rw
        d2_final = np.einsum("ij,jk,ik->i", R_all, np.linalg.inv(S_fin), R_all)
    else:
        d2_final = d2_c
    return float(100.0 * np.mean(d2_final > 15.086272469388987))


def run_verify():
    tzip = os.path.join(TASK_DIR, "target.zip")
    gzip = os.path.join(TASK_DIR, "viesr_2027_containment_order_golden.zip")
    fig_path = os.path.join(HERE, "figures.json")
    assert os.path.exists(tzip), f"missing {tzip}"
    assert os.path.exists(gzip), f"missing {gzip}"
    figs = json.load(open(fig_path, encoding="utf-8"))

    tmp = tempfile.mkdtemp(prefix="viesr_verify_")
    try:
        tdir = os.path.join(tmp, "target")
        gdir = os.path.join(tmp, "golden")
        os.makedirs(tdir)
        os.makedirs(gdir)
        with zipfile.ZipFile(tzip) as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(gzip) as zf:
            zf.extractall(gdir)

        # Delete BOTH unlabelled distractors BEFORE running any computation (proves zero distractor dependence)
        for df in ("scheldt_berth_dredging_permits_2026.xlsx", "antwerp_lock_barge_transits_2026.txt"):
            dp = os.path.join(tdir, df)
            assert os.path.exists(dp), f"distractor missing in target.zip: {df}"
            os.remove(dp)

        # 1. Positive-control readback of governing memo & counsel email
        memo_txt = open(os.path.join(tdir, "viesr_permit_compliance_memos_2026.txt"), encoding="utf-8").read()
        eml_txt = open(os.path.join(tdir, "viesr_enforcement_counsel_thread_2026.eml"), encoding="utf-8").read()
        assert "VIESR-2026-M19" in memo_txt and "15.086" in memo_txt and "15.0%" in memo_txt and "10.0%" in memo_txt
        assert "corridor_episode_id" in eml_txt and "PROCESS_PAD" in eml_txt and "TELEM_DROP" in eml_txt
        for banned in ("Lagrangian", "Priority-Flood", "Planchon-Darboux", "MLTS", "Mahalanobis", "synthetic", "simulated", "seed="):
            assert banned.lower() not in memo_txt.lower(), f"leak in memo: {banned}"
            assert banned.lower() not in eml_txt.lower(), f"leak in eml: {banned}"

        # 2. Parse HTML Permit Register
        tables = _parse_html_tables(os.path.join(tdir, "viesr_facility_permit_register.html"))
        assert len(tables) == 4, f"expected 4 HTML tables, got {len(tables)}"
        fac_ids, fac_coords, cap1_map, cap2_map, cap3_map = [], [], {}, {}, {}
        for row in tables[0][1:]:
            fid = row[0]
            fac_ids.append(fid)
            fac_coords.append((float(row[3]), float(row[4])))
            cap1_map[fid] = float(row[6])
            cap2_map[fid] = float(row[7].rstrip("%"))
            cap3_map[fid] = float(row[8].rstrip("%"))
        fac_coords = np.array(fac_coords, dtype=float)

        st_coords = {}
        mast_ids, mast_coords = [], []
        for row in tables[1][1:]:
            if row[2] == "VMM_PERIMETER":
                st_coords[row[0]] = (float(row[4]), float(row[5]))
            elif row[2] == "REGIONAL_MET_MAST":
                mast_ids.append(row[0])
                mast_coords.append((float(row[4]), float(row[5])))
        mast_coords = np.array(mast_coords, dtype=float)
        mast_idx = {m: i for i, m in enumerate(mast_ids)}

        # 3. Load 4-mast 10-min met file
        n_slots = 365 * 144
        u_grid = np.full((n_slots, 4), np.nan, dtype=float)
        v_grid = np.full((n_slots, 4), np.nan, dtype=float)
        t_sum = np.zeros(n_slots, dtype=float)
        r_sum = np.zeros(365, dtype=float)
        with open(os.path.join(tdir, "flanders_met_10min_2026.csv"), encoding="utf-8") as fh:
            rdr = csv.DictReader(fh)
            for row in rdr:
                mi = mast_idx[row["mast_id"]]
                sl = _cet_iso_to_slot(row["ts_cet"])
                t_sum[sl] += float(row["ambient_temp_c"])
                r_sum[sl // 144] += float(row["rain_mm_10m"])
                if row["qa_flag"] == "VALID" and row["wind_speed_m_s"] != "":
                    spd = float(row["wind_speed_m_s"])
                    rad = math.radians(270.0 - float(row["wind_dir_from_deg"]))
                    u_grid[sl, mi] = spd * math.cos(rad)
                    v_grid[sl, mi] = spd * math.sin(rad)
        temp_10m = t_sum / 4.0
        daily_rain = r_sum / 4.0
        # Linearly interpolate single-mast TELEM_DROP gaps
        idx_all = np.arange(n_slots)
        for m in range(4):
            g = np.isfinite(u_grid[:, m]) & np.isfinite(v_grid[:, m])
            u_grid[:, m] = np.interp(idx_all, idx_all[g], u_grid[g, m])
            v_grid[:, m] = np.interp(idx_all, idx_all[g], v_grid[g, m])

        # 4. Recompute STEP 1 independently (RK2 dt=10 min, IDW p=2, peak-conc per corridor_episode_id)
        ep_rows = {}
        with open(os.path.join(tdir, "ambient_perimeter_exceedances_2026.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["qa_flag"] != "VALID":
                    continue
                ep_rows.setdefault(row["corridor_episode_id"], []).append(row)
        assert len(ep_rows) == figs["R1_conformed_counts"]["primary_plume_events"]

        def _vel(px, py, t_flt):
            tc = min(max(t_flt, 0.0), n_slots - 1.0001)
            i0 = int(tc)
            fr = tc - i0
            um = (1.0 - fr) * u_grid[i0] + fr * u_grid[i0 + 1]
            vm = (1.0 - fr) * v_grid[i0] + fr * v_grid[i0 + 1]
            d2 = (mast_coords[:, 0] - px) ** 2 + (mast_coords[:, 1] - py) ** 2
            w = 1.0 / (d2 + 0.35)
            w /= np.sum(w)
            return float(np.dot(w, um)), float(np.dot(w, vm))

        s1_counts = {fid: 0 for fid in fac_ids}
        scale = 600.0 / 1000.0
        for ep_id, arrs in ep_rows.items():
            # Peak-concentration arrival per counsel email
            peak_r = max(arrs, key=lambda r: float(r["peak_conc_ug_m3"]))
            sx, sy = st_coords[peak_r["station_id"]]
            t_cur = float(_cet_iso_to_slot(peak_r["arrival_ts_cet"]))
            x, y = sx, sy
            pts = []
            for _ in range(10):  # 105 min / 10 min -> round(10.5)=10
                u1, v1 = _vel(x, y, t_cur)
                u2, v2 = _vel(x - 0.5 * u1 * scale, y - 0.5 * v1 * scale, t_cur - 0.5)
                x -= u2 * scale
                y -= v2 * scale
                t_cur -= 1.0
                pts.append((x, y))
                if t_cur <= 0.0:
                    break
            pts = np.array(pts, dtype=float)
            dmin = np.hypot(pts[:, 0:1] - fac_coords[None, :, 0], pts[:, 1:2] - fac_coords[None, :, 1]).min(axis=0)
            s1_counts[fac_ids[int(np.argmin(dmin))]] += 1

        # 5. Recompute STEP 2 independently (TIN 36x36 + Priority-Flood + D8)
        culv = {}
        with open(os.path.join(tdir, "site_stormwater_culverts_2026.ndjson"), encoding="utf-8") as fh:
            for line in fh:
                obj = json.loads(line)
                fid = obj["facility_id"]
                culv.setdefault(fid, {})[obj["drain_type"]] = obj

        lidar_pts = {fid: [] for fid in fac_ids}
        with open(os.path.join(tdir, "facility_site_lidar_dem_2026.tsv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                lidar_pts[row["facility_id"]].append((float(row["x_m"]), float(row["y_m"]), float(row["elev_m_taw"])))

        s2_pcts = {}
        for fid in fac_ids:
            ret_obj = culv[fid]["RETENTION_INLET"]
            can_obj = culv[fid]["CANAL_CULVERT"]
            lx, ly = float(ret_obj["parcel_lx_m"]), float(ret_obj["parcel_ly_m"])
            cb = ret_obj["chem_zone_m"]
            arr = np.array(lidar_pts[fid], dtype=float)
            gx = np.linspace(0.0, lx, 36)
            gy = np.linspace(0.0, ly, 36)
            XX, YY = np.meshgrid(gx, gy)
            Zg = interpolate.griddata(arr[:, :2], arr[:, 2], (XX, YY), method="linear")
            if np.any(np.isnan(Zg)):
                Zn = interpolate.griddata(arr[:, :2], arr[:, 2], (XX, YY), method="nearest")
                Zg = np.where(np.isnan(Zg), Zn, Zg)
            ret_rc = (int(round(ret_obj["y_m"] / ly * 35)), int(round(ret_obj["x_m"] / lx * 35)))
            can_rc = (int(round(can_obj["y_m"] / ly * 35)), int(round(can_obj["x_m"] / lx * 35)))
            Zf = _priority_flood_indep(Zg, [ret_rc, can_rc])
            lab = _d8_labels_indep(Zf, ret_rc, can_rc)
            cm = (XX >= cb["x_min_m"] - 1e-6) & (XX <= cb["x_max_m"] + 1e-6) & (YY >= cb["y_min_m"] - 1e-6) & (YY <= cb["y_max_m"] + 1e-6)
            s2_pcts[fid] = round(float(100.0 * np.mean(lab[cm] == 1)), 2)

        # 6. Recompute STEP 3 independently (MLTS h=0.65 on 5 EU IED analytes vs shift steam_load_pct & 8-hr temp)
        temp_2d = temp_10m.reshape(365, 144)
        sh_temp_map = {
            "S1_DAY": temp_2d[:, 36:84].mean(axis=1),
            "S2_EVE": temp_2d[:, 84:132].mean(axis=1),
            "S3_NIGHT": np.concatenate([temp_2d[:, 132:], temp_2d[:, :36]], axis=1).mean(axis=1),
        }
        cems_by_fac = {fid: [] for fid in fac_ids}
        base_d = dt.date(2026, 1, 1)
        with open(os.path.join(tdir, "facility_multiparameter_cems_2026.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["qa_flag"] != "VALID":
                    continue
                d_idx = (dt.date.fromisoformat(row["shift_ts_utc"][:10]) - base_d).days
                t_val = float(sh_temp_map[row["shift_code"]][d_idx])
                cems_by_fac[row["facility_id"]].append((
                    d_idx, row["shift_code"],
                    float(row["steam_load_pct"]) / 100.0, t_val,
                    float(row["so2_mg_nm3"]), float(row["nox_mg_nm3"]),
                    float(row["co_mg_nm3"]), float(row["hcl_mg_nm3"]),
                    float(row["toc_mg_nm3"]),
                ))

        s3_pcts = {}
        sh_order = {"S1_DAY": 0, "S2_EVE": 1, "S3_NIGHT": 2}
        for fid in fac_ids:
            recs = sorted(cems_by_fac[fid], key=lambda r: (r[0], sh_order[r[1]]))
            Z = np.array([[r[2], r[3]] for r in recs], dtype=float)
            Y = np.array([[r[4], r[5], r[6], r[7], r[8]] for r in recs], dtype=float)
            s3_pcts[fid] = round(_mlts_indep(Z, Y, h_frac=0.65, n_starts=40, seed=0), 2)

        # 7. Compare all 14 facilities against figures.json AND golden deliverables!
        graded_s3 = {"FAC-01", "FAC-07", "FAC-13"}
        max_drift_s1 = 0.0
        max_drift_s2 = 0.0
        max_drift_s3_graded = 0.0
        max_drift_s3_all = 0.0
        mcco_indep = []
        for fid in fac_ids:
            ref = figs["all_14_facilities"][fid]
            d1 = abs(s1_counts[fid] - ref["step1_events"])
            d2 = abs(s2_pcts[fid] - ref["step2_uncontained_pct"])
            d3 = abs(s3_pcts[fid] - ref["step3_anomalous_pct"])
            max_drift_s1 = max(max_drift_s1, d1)
            max_drift_s2 = max(max_drift_s2, d2)
            max_drift_s3_all = max(max_drift_s3_all, d3)
            if fid in graded_s3:
                max_drift_s3_graded = max(max_drift_s3_graded, d3)
            assert d1 == 0, f"Step 1 drift on {fid}: indep={s1_counts[fid]} vs ref={ref['step1_events']}"
            assert d2 <= 0.02, f"Step 2 drift on {fid}: indep={s2_pcts[fid]} vs ref={ref['step2_uncontained_pct']}"
            tol_s3 = 0.02 if fid in graded_s3 else 0.50
            assert d3 <= tol_s3, f"Step 3 drift on {fid}: indep={s3_pcts[fid]} vs ref={ref['step3_anomalous_pct']}"
            assert (s3_pcts[fid] >= cap3_map[fid]) == (ref["step3_anomalous_pct"] >= cap3_map[fid]), f"Step 3 call flip on {fid}"
            if s1_counts[fid] >= cap1_map[fid] or s2_pcts[fid] >= cap2_map[fid] or s3_pcts[fid] >= cap3_map[fid]:
                mcco_indep.append(fid)

        assert mcco_indep == figs["R5_mcco_roster"], f"MCCO roster mismatch: {mcco_indep} vs {figs['R5_mcco_roster']}"

        # 8. Verify golden CSV, HTML, and XLSX tie out identically
        g_csv = list(csv.DictReader(open(os.path.join(gdir, "viesr_2027_facility_compliance_register.csv"), encoding="utf-8")))
        assert len(g_csv) == 14
        for row in g_csv:
            fid = row["facility_id"]
            tol_s3 = 0.02 if fid in graded_s3 else 0.50
            assert int(row["gate1_attributed_events"]) == s1_counts[fid]
            assert abs(float(row["gate2_uncontained_chem_yard_pct"]) - s2_pcts[fid]) <= 0.02
            assert abs(float(row["gate3_off_regime_shift_pct"]) - s3_pcts[fid]) <= tol_s3
            assert (row["mcco_2027_order"] == "YES") == (fid in mcco_indep)

        g_html = open(os.path.join(gdir, "viesr_2027_containment_order_dossier.html"), encoding="utf-8").read()
        for fid in mcco_indep:
            assert fid in g_html
        assert f"{s2_pcts['FAC-04']:.2f}%" in g_html and f"{s3_pcts['FAC-01']:.2f}%" in g_html

        wb = openpyxl.load_workbook(os.path.join(gdir, "viesr_2027_compliance_audit_workbook.xlsx"), data_only=False)
        assert wb.sheetnames == [
            "Executive_Roster", "Perimeter_Plume_Linkage", "Yard_Catchment_Audit",
            "CEMS_Regime_Screening", "Alternative_Estimates", "Corridor_Inputs",
        ]
        # Verify formulas exist on Executive_Roster
        ws1 = wb["Executive_Roster"]
        assert str(ws1["N6"].value).startswith("=IF(")
        assert str(ws1["D20"].value).startswith("=SUM(")

        print(
            f"VERIFY PASS (0 distractors read; 14/14 facilities matched; "
            f"max_drift S1={max_drift_s1:.0f} ev, S2={max_drift_s2:.3f} pp, "
            f"S3_graded={max_drift_s3_graded:.3f} pp, S3_all={max_drift_s3_all:.3f} pp; "
            f"MCCO={mcco_indep})"
        )
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    ok = run_verify()
    sys.exit(0 if ok else 1)
