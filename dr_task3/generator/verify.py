#!/usr/bin/env python3
"""Independent verifier for dr_task3 Architecture 6 (v6) - Hanbit Quartz & SiC Corp.

Reads ONLY dr_task3/target.zip and dr_task3/golden.zip (never imports core.py or build.py),
recomputes every graded figure and the 2028-H2 reserve-floor breach call on a completely
independent code path:
  - Step 1: exact 2022-2027 ledger conservation + bailment deduction + independent
            active-set linear system (Fictitious Default) clearing solver with conservation check
  - Step 2: independent ECDF step-integral order-statistic renewal + historical k=2 40h check
  - Step 3: independent multi-commodity LP solver with explicit primal feasibility + strong
            duality certificate (c^T x == b^T y, A^T y >= c, y >= 0)
  - Read-back of hqsm_depot_operations_spec.docx (with positive controls), figures.json,
    hanbit_2028_2029_reserve_forecast.csv, and hanbit_crucible_reserve_dashboard.html.
"""

import csv
import json
import math
import shutil
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

import docx
import openpyxl

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
HORIZONS = ["2028-H1", "2028-H2", "2029-H1", "2029-H2"]
FLOOR = 1190.0


def _solve_linear_system(A, b):
    """Independent Gaussian elimination with partial pivoting for small dense systems."""
    n = len(b)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-14:
            raise RuntimeError("Singular linear system in clearing active-set solve")
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col and abs(M[r][col]) > 1e-15:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def _independent_clearing_active_set(e_vec, L_mat):
    """Independent Eisenberg-Noe Lemma 4 Fictitious Default active-set linear solver."""
    n = len(e_vec)
    p_bar = [sum(L_mat[i]) for i in range(n)]
    Pi = [[(L_mat[i][j] / p_bar[i] if p_bar[i] > 0 else 0.0) for j in range(n)] for i in range(n)]
    defaulted = set()
    p = list(p_bar)
    for _ in range(n + 2):
        # Solve p_i = e_i + sum_{k in D} Pi[k][i] p_k + sum_{k not in D} Pi[k][i] p_bar[k] for i in D
        D_list = sorted(defaulted)
        if D_list:
            m = len(D_list)
            A = [[0.0] * m for _ in range(m)]
            b = [0.0] * m
            for r_idx, i in enumerate(D_list):
                rhs = e_vec[i] + sum(Pi[k][i] * p_bar[k] for k in range(n) if k not in defaulted)
                b[r_idx] = rhs
                for c_idx, k in enumerate(D_list):
                    A[r_idx][c_idx] = (1.0 if i == k else 0.0) - Pi[k][i]
            p_D = _solve_linear_system(A, b)
            p = list(p_bar)
            for idx, i in enumerate(D_list):
                p[i] = max(0.0, min(p_bar[i], p_D[idx]))
        else:
            p = list(p_bar)

        new_default = set(defaulted)
        for i in range(n):
            avail = e_vec[i] + sum(Pi[k][i] * p[k] for k in range(n))
            if avail < p_bar[i] - 1e-9:
                new_default.add(i)
        if new_default == defaulted:
            break
        defaulted = new_default

    # Independently assert exact fixed-point equilibrium residual < 1e-9
    for i in range(n):
        avail = e_vec[i] + sum(Pi[k][i] * p[k] for k in range(n))
        target = min(p_bar[i], avail)
        assert abs(p[i] - target) < 1e-9, f"Clearing equilibrium residual fail on node {i}: {p[i]} vs {target}"

    inflows = [sum(Pi[k][i] * p[k] for k in range(n)) for i in range(n)]
    return p, inflows


def _independent_ecdf_k_integral(samples, k):
    """Exact Riemann-Stieltjes integral of [S_hat(t)]^k dt for completed lifetime samples."""
    xs = sorted(samples)
    n = len(xs)
    total = 0.0
    prev_t = 0.0
    for idx, t in enumerate(xs):
        surv = (n - idx) / float(n)
        total += (t - prev_t) * (surv ** k)
        prev_t = t
    return total


def _independent_simplex_max(c, A, b):
    """Independent Bland-rule Simplex LP solver returning (opt_val, primal_x, dual_y) with strong-duality check."""
    m = len(b)
    n = len(c)
    W = n + m
    T = [[0.0] * (W + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            T[i][j] = float(A[i][j])
        T[i][n + i] = 1.0
        T[i][W] = float(b[i])
    for j in range(n):
        T[m][j] = -float(c[j])
    B = [n + i for i in range(m)]

    for _ in range(5000):
        col = next((j for j in range(W) if T[m][j] < -1e-9), -1)
        if col < 0:
            break
        row = -1
        best = float("inf")
        for i in range(m):
            if T[i][col] > 1e-10:
                rat = T[i][W] / T[i][col]
                if rat < best - 1e-12 or (abs(rat - best) <= 1e-12 and B[i] < B[row]):
                    best = rat
                    row = i
        if row < 0:
            raise RuntimeError("Unbounded LP")
        piv = T[row][col]
        for j in range(W + 1):
            T[row][j] /= piv
        for i in range(m + 1):
            if i != row and abs(T[i][col]) > 1e-15:
                fac = T[i][col]
                for j in range(W + 1):
                    T[i][j] -= fac * T[row][j]
        B[row] = col

    x = [0.0] * n
    for i in range(m):
        if B[i] < n:
            x[B[i]] = max(0.0, T[i][W])
    y = [T[m][n + i] for i in range(m)]
    primal_obj = sum(c[j] * x[j] for j in range(n))
    dual_obj = sum(b[i] * y[i] for i in range(m))

    # Assert primal feasibility, dual feasibility, and strong duality!
    for j in range(n):
        assert x[j] >= -1e-7, f"Primal non-negativity fail x[{j}]={x[j]}"
    for i in range(m):
        lhs = sum(A[i][j] * x[j] for j in range(n))
        assert lhs <= b[i] + 1e-6, f"Primal constraint {i} violated: {lhs} > {b[i]}"
        assert y[i] >= -1e-7, f"Dual non-negativity fail y[{i}]={y[i]}"
    for j in range(n):
        aty = sum(A[i][j] * y[i] for i in range(m))
        assert aty >= c[j] - 1e-6, f"Dual constraint {j} violated: {aty} < {c[j]}"
    assert abs(primal_obj - dual_obj) < 1e-5, f"Strong duality gap: primal={primal_obj} vs dual={dual_obj}"
    return primal_obj, x, y


def verify():
    tmp = Path(tempfile.mkdtemp(prefix="verify-dr_task3-"))
    try:
        tdir = tmp / "target"
        gdir = tmp / "golden"
        with zipfile.ZipFile(TASK_DIR / "target.zip", "r") as zf:
            zf.extractall(tdir)
        with zipfile.ZipFile(TASK_DIR / "golden.zip", "r") as zf:
            zf.extractall(gdir)
        # Support either flat or target/ prefixed zip layout
        if (tdir / "target").is_dir():
            tdir = tdir / "target"
        if (gdir / "golden").is_dir():
            gdir = gdir / "golden"

        # ------------------------------------------------------------------
        # 0. Read back governing spec DOCX with positive control
        # ------------------------------------------------------------------
        doc = docx.Document(str(tdir / "hqsm_depot_operations_spec.docx"))
        doc_text = "\n".join(p.text for p in doc.paragraphs)
        assert "HQSM-OPS-300MM-2027-R4" in doc_text, "Positive control failed on ops spec DOCX"
        assert "1,190.0 crucibles" in doc_text, "Continuity floor missing from ops spec DOCX"
        assert "strictly pro-rata" in doc_text, "Pro-rata clearing clause missing from ops spec DOCX"
        assert "scrapping all k loaded crucibles simultaneously" in doc_text, "Full-charge scrap clause missing"
        assert "strictly limited to ISO-4 certified shuttle lanes" in doc_text, "ISO-4 EUV shuttle rule missing"

        # ------------------------------------------------------------------
        # 1. Independent Step 1: 2022-2027 conservation + surviving serials + bailment + clearing
        # ------------------------------------------------------------------
        dep_bal = defaultdict(int)
        ser_bal = defaultdict(int)
        open_tot = 0
        rec_tot = 0
        iss_tot = 0
        shut_tot = 0
        with open(tdir / "physical_movement_ledger.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                qd = int(r["qty_delta"])
                et = r["event_type"]
                dep_bal[r["depot_code"]] += qd
                ser_bal[r["crucible_serial"]] += qd
                assert ser_bal[r["crucible_serial"]] in (0, 1), f"Invalid serial running balance on {r['crucible_serial']}"
                if et == "OPENING_BALANCE":
                    open_tot += qd
                elif et == "MELTER_RECEIPT":
                    rec_tot += qd
                elif et == "PULLER_ISSUE":
                    iss_tot += -qd
                elif et in ("INTER_DEPOT_SHUTTLE_OUT", "INTER_DEPOT_SHUTTLE_IN"):
                    shut_tot += qd
        assert shut_tot == 0, f"Shuttle ledger not zero-sum: {shut_tot}"
        phys_floor = sum(dep_bal.values())
        surviving_serials = sum(1 for v in ser_bal.values() if v == 1)
        assert open_tot + rec_tot - iss_tot == phys_floor == surviving_serials == 1094, (
            f"Ledger conservation/serial mismatch: floor={phys_floor}, surviving={surviving_serials}"
        )

        bail_tot = 0
        with open(tdir / "fab_bailment_balances.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                bail_tot += int(r["bailment_units"])
        hqsm_own = phys_floor - bail_tot
        assert hqsm_own == 977, f"Expected 977 HQSM own floor, got {hqsm_own}"

        # HQSM own floor comes from ledger - bailment; 6 external partners come from pool_warehouse_audits.csv
        entities = ["HQSM"]
        e_vec = [float(hqsm_own)]
        with open(tdir / "pool_warehouse_audits.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["entity_id"] == "HQSM":
                    continue
                entities.append(r["entity_id"])
                e_vec.append(float(r["audited_own_floor_units"]))
        ent_idx = {e: i for i, e in enumerate(entities)}
        assert len(entities) == 7

        n_ent = len(entities)
        L_mat = [[0.0] * n_ent for _ in range(n_ent)]
        with open(tdir / "pool_swap_obligations.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                L_mat[ent_idx[r["obligor_entity"]]][ent_idx[r["counterparty_entity"]]] += float(r["crucible_units_owed"])

        p_clear, inflows = _independent_clearing_active_set(e_vec, L_mat)
        hq_i = ent_idx["HQSM"]
        s1_inflow = inflows[hq_i]
        s1_s0 = e_vec[hq_i] + s1_inflow - p_clear[hq_i]

        # ------------------------------------------------------------------
        # 2. Independent Step 2: Bimodal ECDF order-statistic renewal + k=2 40h check
        # ------------------------------------------------------------------
        k1_by_tier = defaultdict(list)
        k2_all = []
        k1_all = []
        log_consumed = 0
        with open(tdir / "puller_consumption_log.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                k = int(r["chambers_k"])
                dur = float(r["run_duration_hours"])
                log_consumed += int(r["crucibles_consumed"])
                if k == 1:
                    k1_by_tier[r["finish_tier"]].append(dur)
                    k1_all.append(dur)
                elif k == 2:
                    k2_all.append(dur)
        assert log_consumed == iss_tot, f"Puller log {log_consumed} != ledger issues {iss_tot}"

        # Empirical k=2 40-hour survival validation check
        obs_s2_40 = sum(1 for x in k2_all if x > 40.0) / float(len(k2_all))
        pred_s1_40 = sum(1 for x in k1_all if x > 40.0) / float(len(k1_all))
        pred_s2_40 = pred_s1_40 ** 2
        assert abs(pred_s2_40 - obs_s2_40) < 0.03, f"k=2 40h validation drift: {pred_s2_40:.4f} vs {obs_s2_40:.4f}"

        wb_road = openpyxl.load_workbook(tdir / "fab_process_roadmap.xlsx", data_only=True)
        ws_r = wb_road["Line_Pull_Roadmap"]
        demand_by_h = [0.0] * 4
        for row in ws_r.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            tier = str(row[2])
            ks = [int(row[4]), int(row[6]), int(row[8]), int(row[10])]
            hrs = [float(row[5]), float(row[7]), float(row[9]), float(row[11])]
            for hi in range(4):
                e_min = _independent_ecdf_k_integral(k1_by_tier[tier], ks[hi])
                demand_by_h[hi] += hrs[hi] * ks[hi] / e_min

        # ------------------------------------------------------------------
        # 3. Independent Step 3: Multi-commodity capacitated LP with strong duality
        # ------------------------------------------------------------------
        wb_mel = openpyxl.load_workbook(tdir / "melter_supply_allocations.xlsx", data_only=True)
        mel_alloc = defaultdict(int)
        melters = set()
        for row in wb_mel["Contracted_Allocations"].iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            mel_alloc[(str(row[0]), str(row[1]), str(row[3]))] = int(row[4])
            melters.add(str(row[1]))
        melters = sorted(melters)

        mel_lanes = defaultdict(set)
        for row in wb_mel["Authorized_Melter_Lanes"].iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            mel_lanes[str(row[0])].add(str(row[2]))

        cert = {}
        bay_slots = {}
        slot_wt = {}
        intake_cap = {}
        depots = set()
        tiers = set()
        with open(tdir / "depot_etch_certifications.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                h, d, g = r["half_year"], r["depot_code"], r["finish_tier"]
                depots.add(d)
                tiers.add(g)
                cert[(d, g)] = (r["etch_cert_status"].strip().upper() == "YES")
                bay_slots[(h, d)] = float(r["shared_depot_etch_slots"])
                slot_wt[g] = float(r["grade_slot_weight"])
                intake_cap[(h, d, g)] = float(r["depot_grade_intake_cap"])
        depots = sorted(depots)
        tiers = sorted(tiers)

        shuttles = []
        with open(tdir / "inter_depot_shuttle_permits.tsv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                shuttles.append((
                    r["from_depot"], r["to_depot"],
                    float(r["shared_van_cap_per_half_year"]),
                    r["iso4_euv_allowed"].strip().upper() == "YES",
                ))

        supply_by_h = []
        for h in HORIZONS:
            # Build variables: x_(m,d,g) for authorized certified lanes, s_(cid,g) for permitted shuttles
            var_x = {}
            var_s = {}
            idx = 0
            for m in melters:
                for d in sorted(mel_lanes[m]):
                    for g in tiers:
                        if cert.get((d, g), False) and mel_alloc[(h, m, g)] > 0:
                            var_x[(m, d, g)] = idx
                            idx += 1
            for cid, (u_d, v_d, cap, iso4) in enumerate(shuttles):
                for g in tiers:
                    if g == "300mm-EUV" and not iso4:
                        continue
                    if not cert.get((u_d, g), False):
                        continue
                    var_s[(cid, g)] = idx
                    idx += 1
            n_vars = idx
            c = [0.0] * n_vars
            for k_x, vi in var_x.items():
                c[vi] = 1.0

            A, b = [], []
            # (a) Melter supply allocation caps
            for m in melters:
                for g in tiers:
                    row = [0.0] * n_vars
                    used = False
                    for d in depots:
                        if (m, d, g) in var_x:
                            row[var_x[(m, d, g)]] = 1.0
                            used = True
                    if used:
                        A.append(row)
                        b.append(float(mel_alloc[(h, m, g)]))
            # (b) Shared grade-weighted depot cleanroom etch-bay slot budgets
            for d in depots:
                row = [0.0] * n_vars
                for m in melters:
                    for g in tiers:
                        if (m, d, g) in var_x:
                            row[var_x[(m, d, g)]] = slot_wt[g]
                A.append(row)
                b.append(bay_slots[(h, d)])
            # (c) Shared shuttle corridor van capacities
            for cid, (_, _, cap, _) in enumerate(shuttles):
                row = [0.0] * n_vars
                for g in tiers:
                    if (cid, g) in var_s:
                        row[var_s[(cid, g)]] = 1.0
                A.append(row)
                b.append(cap)
            # (d) Net fab delivery non-negativity & depot-grade intake ceiling
            for d in depots:
                for g in tiers:
                    r_neg = [0.0] * n_vars
                    r_cap = [0.0] * n_vars
                    for m in melters:
                        if (m, d, g) in var_x:
                            r_neg[var_x[(m, d, g)]] = -1.0
                            r_cap[var_x[(m, d, g)]] = 1.0
                    for cid, (u_d, v_d, _, _) in enumerate(shuttles):
                        if (cid, g) not in var_s:
                            continue
                        if v_d == d:
                            r_neg[var_s[(cid, g)]] -= 1.0
                            r_cap[var_s[(cid, g)]] += 1.0
                        if u_d == d:
                            r_neg[var_s[(cid, g)]] += 1.0
                            r_cap[var_s[(cid, g)]] -= 1.0
                    A.append(r_neg)
                    b.append(0.0)
                    A.append(r_cap)
                    b.append(intake_cap[(h, d, g)])

            opt_val, _, _ = _independent_simplex_max(c, A, b)
            supply_by_h.append(opt_val)

        # ------------------------------------------------------------------
        # 4. Combine Reserve Balance & Compare Against figures.json & golden.zip
        # ------------------------------------------------------------------
        reserves = []
        bal = s1_s0
        for hi in range(4):
            bal += supply_by_h[hi] - demand_by_h[hi]
            reserves.append(bal)
        breach = next((h for h, v in zip(HORIZONS, reserves) if v <= FLOOR), "After 2029")
        assert breach == "2028-H2", f"Expected 2028-H2 breach, got {breach} with reserves {reserves}"

        figs = json.loads((HERE / "figures.json").read_text(encoding="utf-8"))
        assert figs["breach_period"] == breach
        assert abs(round(s1_inflow, 1) - figs["S1_pool_realized_inflow"]) < 1e-6
        assert abs(round(s1_s0, 1) - figs["S1_opening_reserve_s0"]) < 1e-6
        assert abs(round(demand_by_h[1], 1) - figs["S2_demand_2028h2"]) < 1e-6
        assert abs(round(demand_by_h[2], 1) - figs["S2_demand_2029h1"]) < 1e-6
        assert abs(round(supply_by_h[1], 1) - figs["S3_supply_2028h2"]) < 1e-6
        assert abs(round(supply_by_h[2], 1) - figs["S3_supply_2029h1"]) < 1e-6
        for hi, h in enumerate(HORIZONS):
            assert abs(round(reserves[hi], 1) - figs["horizons"][h]["ending_reserve"]) < 1e-6

        # Verify golden.zip deliverables read back identically
        g_files = sorted(p.name for p in gdir.iterdir() if p.is_file())
        assert g_files == ["hanbit_2028_2029_reserve_forecast.csv", "hanbit_crucible_reserve_dashboard.html"], f"Unexpected golden files: {g_files}"
        with open(gdir / "hanbit_2028_2029_reserve_forecast.csv", encoding="utf-8") as fh:
            rows = {r["review_period"]: r for r in csv.DictReader(fh)}
        assert float(rows["2027-12-31"]["opening_reserve_crucibles"]) == round(s1_s0, 1)
        assert float(rows["2027-12-31"]["pool_realized_inflow_crucibles"]) == round(s1_inflow, 1)
        for hi, h in enumerate(HORIZONS):
            assert float(rows[h]["projected_puller_consumption_crucibles"]) == round(demand_by_h[hi], 1)
            assert float(rows[h]["deliverable_qualified_supply_crucibles"]) == round(supply_by_h[hi], 1)
            assert float(rows[h]["ending_reserve_crucibles"]) == round(reserves[hi], 1)
        assert rows["2028-H2"]["floor_breach_flag"] == "YES"
        assert rows["2028-H1"]["floor_breach_flag"] == "NO"

        html = (gdir / "hanbit_crucible_reserve_dashboard.html").read_text(encoding="utf-8")
        for tok in ("2028-H2", "%.1f" % s1_inflow, "%.1f" % demand_by_h[1], "%.1f" % demand_by_h[2],
                    "%.1f" % supply_by_h[1], "%.1f" % supply_by_h[2], f"{s1_s0:,.1f}", f"{reserves[1]:,.1f}"):
            assert tok in html, f"Missing verified figure {tok} in golden HTML"

        print("PASS dr_task3 verify.py (independent code path, strong duality & active-set clearing verified):")
        print("  S1: inflow=%.1f, S_0=%.1f" % (s1_inflow, s1_s0))
        print("  S2: D=(%.1f, %.1f, %.1f, %.1f)  [k=2 40h obs=%.4f pred=%.4f]" % (*demand_by_h, obs_s2_40, pred_s2_40))
        print("  S3: R_eff=(%.1f, %.1f, %.1f, %.1f)" % tuple(supply_by_h))
        print("  Reserve=(%.1f, %.1f, %.1f, %.1f) -> First breach: %s" % (*reserves, breach))
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(verify())
