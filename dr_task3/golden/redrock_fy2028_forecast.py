#!/usr/bin/env python3
"""Redrock Accredited Testing and Metrology Cooperative -- FY2028 Workload & Staffing Forecast.

Standalone reproducible forecast reproducing all three independent analytical workstreams
and the FY2028 Q1-Q4 supplemental certified technician block commitment strictly from the
shipped operational files under target/.

Usage:
  python3 redrock_fy2028_forecast.py [--target <path_to_target_dir>] [--json-out <path>]
"""
import argparse
import csv
import difflib
import json
import math
import random
import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from pathlib import Path

import openpyxl

QUARTERS = ("FY28-Q1", "FY28-Q2", "FY28-Q3", "FY28-Q4")
DISCIPLINES = ("GEOTECH", "STEEL_NDT", "PRESSURE", "METROLOGY")
Q3_BENCHMARK_LOAD_HRS = 8600.0
DEFAULT_SIM_SEED = 202905  # CRN seed for coupled Fork-Join block-bootstrap replay


def haversine_mi(lat1, lon1, lat2, lon2):
    r = 3958.7613
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def betaln(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def gauss_legendre(n):
    xs, ws = [], []
    m = (n + 1) // 2
    for i in range(1, m + 1):
        z = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(25):
            p1, p2 = 1.0, 0.0
            for j in range(1, n + 1):
                p3, p2 = p2, p1
                p1 = ((2.0 * j - 1.0) * z * p2 - (j - 1.0) * p3) / j
            pp = n * (z * p1 - p2) / (z * z - 1.0)
            z1 = z
            z = z1 - p1 / pp
            if abs(z - z1) < 1e-14:
                break
        w = 2.0 / ((1.0 - z * z) * pp * pp)
        xs.append(-z)
        ws.append(w)
        if i != n + 1 - i:
            xs.append(z)
            ws.append(w)
    pairs = sorted(zip(xs, ws))
    return [p[0] for p in pairs], [p[1] for p in pairs]


def nelder_mead_2d(fn, x0, step=0.25, maxiter=220, tol=1e-6):
    p0 = [float(x0[0]), float(x0[1])]
    p1 = [p0[0] + step, p0[1]]
    p2 = [p0[0], p0[1] + step]
    simp = [(fn(p0), p0), (fn(p1), p1), (fn(p2), p2)]
    for _ in range(maxiter):
        simp.sort(key=lambda t: t[0])
        if simp[2][0] - simp[0][0] < tol:
            break
        c0 = 0.5 * (simp[0][1][0] + simp[1][1][0])
        c1 = 0.5 * (simp[0][1][1] + simp[1][1][1])
        xr = [2.0 * c0 - simp[2][1][0], 2.0 * c1 - simp[2][1][1]]
        fr = fn(xr)
        if simp[0][0] <= fr < simp[1][0]:
            simp[2] = (fr, xr)
        elif fr < simp[0][0]:
            xe = [c0 + 2.0 * (xr[0] - c0), c1 + 2.0 * (xr[1] - c1)]
            fe = fn(xe)
            simp[2] = (fe, xe) if fe < fr else (fr, xr)
        else:
            xc = [c0 + 0.5 * (simp[2][1][0] - c0), c1 + 0.5 * (simp[2][1][1] - c1)]
            fc = fn(xc)
            if fc < simp[2][0]:
                simp[2] = (fc, xc)
            else:
                b0, b1 = simp[0][1]
                for idx in (1, 2):
                    nx = [b0 + 0.5 * (simp[idx][1][0] - b0), b1 + 0.5 * (simp[idx][1][1] - b1)]
                    simp[idx] = (fn(nx), nx)
    simp.sort(key=lambda t: t[0])
    return simp[0][1]


def percentile(vals, q):
    sv = sorted(vals)
    if not sv:
        return 0.0
    pos = (q / 100.0) * (len(sv) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(sv) - 1)
    frac = pos - lo
    return sv[lo] * (1.0 - frac) + sv[hi] * frac


def poisson_draw(rng, lam):
    if lam <= 0.0:
        return 0
    if lam < 30.0:
        L = math.exp(-lam)
        k, p = 0, 1.0
        while True:
            k += 1
            p *= rng.random()
            if p <= L:
                return k - 1
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))


def sample_discrete(rng, probs):
    u = rng.random()
    acc = 0.0
    for i, pr in enumerate(probs):
        acc += pr
        if u <= acc:
            return i
    return len(probs) - 1


def sample_without_replacement(rng, k, probs):
    avail = [0, 1, 2, 3]
    w = list(probs)
    out = []
    for _ in range(k):
        s = sum(w)
        u = rng.random() * s
        acc = 0.0
        pick = len(avail) - 1
        for i, wi in enumerate(w):
            acc += wi
            if u <= acc:
                pick = i
                break
        out.append(avail.pop(pick))
        w.pop(pick)
    return out


# ---------------------------------------------------------------------------
# Load pinned operational parameters from target/ schedules
# ---------------------------------------------------------------------------
def load_schedules(tdir):
    wb = openpyxl.load_workbook(tdir / "fy2028_contract_pipeline.xlsx", data_only=True)
    ws_cad = wb["Sector Cadence"]
    sector_cadence = {}
    for row in ws_cad.iter_rows(min_row=5, max_row=8, values_only=True):
        sector_cadence[str(row[0]).strip()] = {
            "FY28-Q1": float(row[1]),
            "FY28-Q2": float(row[2]),
            "FY28-Q3": float(row[3]),
            "FY28-Q4": float(row[4]),
        }
    ws_mix = wb["Discipline Mix"]
    q_disc_mix = {}
    for row in ws_mix.iter_rows(min_row=5, max_row=8, values_only=True):
        q_disc_mix[str(row[0]).strip()] = tuple(float(row[i]) for i in range(1, 5))

    iso_root = ET.parse(tdir / "iso2859_protocol_schedule.xml").getroot()
    iso_n, iso_c, iso_mult = {}, {}, {}
    for reg in iso_root.findall("./inspection_regimes/regime"):
        nm = reg.attrib["name"]
        iso_n[nm] = int(reg.attrib["sample_size_n"])
        iso_c[nm] = int(reg.attrib["acceptance_limit_c"])
        iso_mult[nm] = float(reg.attrib["effort_multiplier"])
    base_hours = {}
    for de in iso_root.findall("./base_normal_direct_hours/discipline"):
        base_hours[de.attrib["code"]] = float(de.attrib["normal_direct_bench_hours"])
    lots_per_q = int(iso_root.find("./switching_rules/forecast_cadence").attrib["lots_per_stream_per_quarter"])

    bo_root = ET.parse(tdir / "rig_calibration_blackouts.xml").getroot()
    blackouts = {q: [] for q in QUARTERS}
    for we in bo_root.findall("./scheduled_windows/window"):
        q = we.attrib["fiscal_quarter"]
        d0 = int(we.attrib["day_start_1idx"]) - 1
        d1 = int(we.attrib["day_end_1idx"])
        discs = tuple(DISCIPLINES.index(x.strip()) for x in we.attrib["affected_disciplines"].split(","))
        drop_ded = float(we.attrib["dedicated_capacity_drop_fraction"])
        drop_flt = float(we.attrib["paired_floater_drop_fraction"])
        blackouts[q].append((d0, d1, discs, drop_ded, drop_flt))

    roster = {}
    with open(tdir / "technician_cross_cert_roster.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            q = r["fiscal_quarter"]
            roster[q] = {
                "business_days": int(r["business_days"]),
                "shift_hours": float(r["shift_hours_per_day"]),
                "n_ded": [int(r["dedicated_" + d]) for d in DISCIPLINES],
                "n_float_ab": int(r["permanent_floater_AB"]),
                "n_float_cd": int(r["permanent_floater_CD"]),
                "block_add_ab": int(r["supplemental_block_add_floater_AB"]),
                "block_add_cd": int(r["supplemental_block_add_floater_CD"]),
            }

    return {
        "sector_cadence": sector_cadence,
        "q_disc_mix": q_disc_mix,
        "iso_n": iso_n,
        "iso_c": iso_c,
        "iso_mult": iso_mult,
        "base_hours": base_hours,
        "lots_per_q": lots_per_q,
        "blackouts": blackouts,
        "roster": roster,
    }


# ---------------------------------------------------------------------------
# Step 1: Signed-Graph Conflict Entity Resolution & FY2028 Campaign Intake
# ---------------------------------------------------------------------------
def build_step1_graph(tdir):
    active_accts = {}
    with open(tdir / "hub_registry_extracts.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["account_status"] == "ACTIVE":
                active_accts[r["account_id"]] = r

    # Collect physical evidence from chain_of_custody_manifests.tsv & registry
    acct_permits = defaultdict(set)
    acct_serials = defaultdict(set)
    date_drops = defaultdict(list)  # pickup_date -> [(account_id, lat, lon)]
    has_custody = set()

    for aid, r in active_accts.items():
        if r["permit_ref"].strip():
            acct_permits[aid].add(r["permit_ref"].strip())
        if r["asset_serial_prefix"].strip():
            acct_serials[aid].add(r["asset_serial_prefix"].strip())

    with open(tdir / "chain_of_custody_manifests.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            aid = r["account_id"]
            if aid not in active_accts:
                continue
            has_custody.add(aid)
            if r["permit_ref"].strip():
                acct_permits[aid].add(r["permit_ref"].strip())
            if r["asset_serial_prefix"].strip():
                acct_serials[aid].add(r["asset_serial_prefix"].strip())
            date_drops[r["pickup_date"]].append((aid, float(r["gps_lat"]), float(r["gps_lon"])))

    # Block on first two normalized tokens + sector_code to build candidate pairs cleanly
    blocks = defaultdict(list)
    for aid, r in active_accts.items():
        toks = r["legal_account_name"].lower().split()
        key = (" ".join(toks[:2]), r["sector_code"])
        blocks[key].append(aid)

    # Index simultaneous drop-offs only within candidate blocks for speed
    block_of = {}
    for bk, aids in blocks.items():
        for aid in aids:
            block_of[aid] = bk

    sim_pair_dist = {}
    for d_str, drops in date_drops.items():
        by_bk = defaultdict(list)
        for aid, lat, lon in drops:
            by_bk[block_of[aid]].append((aid, lat, lon))
        for bk, items in by_bk.items():
            if len(items) < 2:
                continue
            for i in range(len(items)):
                u, lat1, lon1 = items[i]
                for j in range(i + 1, len(items)):
                    v, lat2, lon2 = items[j]
                    if u == v:
                        continue
                    pk = (u, v) if u < v else (v, u)
                    dist = haversine_mi(lat1, lon1, lat2, lon2)
                    if dist > sim_pair_dist.get(pk, 0.0):
                        sim_pair_dist[pk] = dist

    pos_edges = []
    conflict_edges = []
    for bk, aids in blocks.items():
        aids_s = sorted(aids)
        for i in range(len(aids_s)):
            u = aids_s[i]
            nu = active_accts[u]["legal_account_name"].lower()
            pu, su = acct_permits[u], acct_serials[u]
            for j in range(i + 1, len(aids_s)):
                v = aids_s[j]
                nv = active_accts[v]["legal_account_name"].lower()
                sim = difflib.SequenceMatcher(None, nu, nv).ratio()
                if sim >= 0.72:
                    pos_edges.append((u, v, sim))
                pv, sv = acct_permits[v], acct_serials[v]
                if pu and pv and not (pu & pv):
                    conflict_edges.append((u, v, "permit", 0.0))
                if su and sv and not (su & sv):
                    conflict_edges.append((u, v, "serial_block", 0.0))
                dist = sim_pair_dist.get((u, v), 0.0)
                if dist >= 60.0:
                    conflict_edges.append((u, v, "simultaneous_county", dist))

    return {
        "active_accts": active_accts,
        "has_custody": has_custody,
        "acct_permits": acct_permits,
        "pos_edges": pos_edges,
        "conflict_edges": conflict_edges,
    }


def _uf(node_ids, edges):
    parent = {u: u for u in node_ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
    comps = defaultdict(list)
    for u in node_ids:
        comps[find(u)].append(u)
    return list(comps.values())


def resolve_step1(graph, sector_cadence, mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="local_search"):
    accts = graph["active_accts"]
    has_custody = graph["has_custody"]
    node_ids = sorted(accts.keys())

    # Full physical conflict graph for audit closure check
    all_neg = defaultdict(set)
    for u, v, kind, dist in graph["conflict_edges"]:
        if kind in ("permit", "serial_block") or (kind == "simultaneous_county" and dist >= min_dist_mi):
            all_neg[u].add(v)
            all_neg[v].add(u)

    def summarize(clusters):
        A_q = {q: 0.0 for q in QUARTERS}
        by_sec = defaultdict(int)
        by_hub = defaultdict(int)
        bad = 0
        for comp in clusters:
            cset = set(comp)
            if any(bool(all_neg[u] & cset) for u in comp):
                bad += 1
            sec_w = defaultdict(int)
            hub_w = defaultdict(int)
            for aid in comp:
                w = 3 if aid in has_custody else 1
                sec_w[accts[aid]["sector_code"]] += w
                hub_w[accts[aid]["hub_code"]] += w
            sec = max(sec_w, key=sec_w.get)
            hub = max(hub_w, key=hub_w.get)
            by_sec[sec] += 1
            by_hub[hub] += 1
            for q in QUARTERS:
                A_q[q] += sector_cadence[sec][q]
        return {
            "active_sites": len(clusters),
            "A_q": A_q,
            "conflict_rate": bad / max(len(clusters), 1),
            "by_sector": dict(by_sec),
            "by_hub": dict(by_hub),
        }

    if mode == "exact_dedup":
        groups = defaultdict(list)
        for aid in node_ids:
            r = accts[aid]
            groups[(r["legal_account_name"].strip().lower(), r["postal_code"].strip())].append(aid)
        return summarize(list(groups.values()))

    if mode == "union_find":
        edges = [(u, v) for u, v, s in graph["pos_edges"] if s >= tau_pos]
        return summarize(_uf(node_ids, edges))

    if mode == "permit_only_split":
        edges = [(u, v) for u, v, s in graph["pos_edges"] if s >= tau_pos]
        out = []
        for comp in _uf(node_ids, edges):
            perms = {next(iter(graph["acct_permits"][u])) for u in comp if graph["acct_permits"][u]}
            if len(perms) <= 1:
                out.append(comp)
            else:
                buckets = defaultdict(list)
                nulls = []
                for u in comp:
                    if graph["acct_permits"][u]:
                        buckets[next(iter(graph["acct_permits"][u]))].append(u)
                    else:
                        nulls.append(u)
                biggest = max(buckets, key=lambda k: len(buckets[k]))
                buckets[biggest].extend(nulls)
                out.extend(buckets.values())
        return summarize(out)

    # Signed-graph conflict-constrained correlation clustering + bridge reassignment
    pos_adj = defaultdict(dict)
    for u, v, s in graph["pos_edges"]:
        if s >= tau_pos:
            pos_adj[u][v] = s
            pos_adj[v][u] = s
    raw_comps = _uf(node_ids, [(u, v) for u, v, s in graph["pos_edges"] if s >= tau_pos])

    resolved = []
    for comp in raw_comps:
        if len(comp) == 1:
            resolved.append(comp)
            continue
        comp_set = set(comp)
        if not any(bool(all_neg[u] & comp_set) for u in comp):
            resolved.append(comp)
            continue

        non_bridge, bridges = [], []
        for u in comp:
            nbrs = [w for w in pos_adj[u] if w in comp_set]
            bridges_conflict = False
            for a_i in range(len(nbrs)):
                for b_i in range(a_i + 1, len(nbrs)):
                    if nbrs[b_i] in all_neg[nbrs[a_i]]:
                        bridges_conflict = True
                        break
                if bridges_conflict:
                    break
            if bridges_conflict and not (all_neg[u] & comp_set) and (u not in has_custody):
                bridges.append(u)
            else:
                non_bridge.append(u)

        sub_clusters = []
        if algo == "pivot":
            order = sorted(non_bridge, key=lambda u: (-sum(pos_adj[u].get(w, 0.0) for w in non_bridge), u))
            unassigned = set(order)
            for p_node in order:
                if p_node not in unassigned:
                    continue
                cl = [p_node]
                unassigned.remove(p_node)
                cands = sorted(
                    [w for w in list(unassigned) if w in pos_adj[p_node] and w not in all_neg[p_node]],
                    key=lambda w: (-pos_adj[p_node][w], w),
                )
                for w in cands:
                    if all(w not in all_neg[m] for m in cl):
                        cl.append(w)
                        unassigned.remove(w)
                sub_clusters.append(cl)
        else:
            nb_edges = []
            nb_set = set(non_bridge)
            for u in non_bridge:
                for v, s in pos_adj[u].items():
                    if v in nb_set and u < v and v not in all_neg[u]:
                        nb_edges.append((s, u, v))
            nb_edges.sort(reverse=True)
            cl_of = {u: i for i, u in enumerate(non_bridge)}
            members_of = {i: [u] for i, u in enumerate(non_bridge)}
            for s, u, v in nb_edges:
                cu, cv = cl_of[u], cl_of[v]
                if cu == cv:
                    continue
                mu, mv = members_of[cu], members_of[cv]
                if any(y in all_neg[x] for x in mu for y in mv):
                    continue
                if algo == "avg_link":
                    avg_s = sum(pos_adj[x].get(y, 0.0) for x in mu for y in mv) / (len(mu) * len(mv))
                    if avg_s < tau_pos - 0.04:
                        continue
                for y in mv:
                    cl_of[y] = cu
                mu.extend(mv)
                del members_of[cv]
            sub_clusters = list(members_of.values())

        for b in bridges:
            if not sub_clusters:
                sub_clusters.append([b])
                continue
            best_ci = max(
                range(len(sub_clusters)),
                key=lambda ci: (
                    max((pos_adj[b].get(m, 0.0) for m in sub_clusters[ci]), default=0.0),
                    sum(pos_adj[b].get(m, 0.0) for m in sub_clusters[ci]),
                ),
            )
            sub_clusters[best_ci].append(b)
        resolved.extend(sub_clusters)

    return summarize(resolved)


# ---------------------------------------------------------------------------
# Step 2: Hierarchical Specimen-Level Beta-Binomial ISO 2859-1 OC Switching
# ---------------------------------------------------------------------------
def build_iso_machine(iso_mult):
    states = [("R", 0, 0), ("N", 0, 0)]
    queue = [("N", 0, 0)]
    seen = set(states)
    while queue:
        reg, cl, mask = queue.pop(0)
        if reg != "N":
            continue
        nxt_p = ("R", 0, 0) if (cl + 1 >= 10 and mask == 0) else ("N", min(cl + 1, 9), (mask << 1) & 0xF)
        if nxt_p not in seen:
            seen.add(nxt_p)
            states.append(nxt_p)
            queue.append(nxt_p)
        nxt_f = ("T", 0, 0) if bin(mask).count("1") >= 1 else ("N", 0, ((mask << 1) | 1) & 0xF)
        if nxt_f not in seen:
            seen.add(nxt_f)
            states.append(nxt_f)
            if nxt_f[0] == "N":
                queue.append(nxt_f)
    for tc in range(5):
        st = ("T", tc, 0)
        if st not in seen:
            seen.add(st)
            states.append(st)
    idx = {s: i for i, s in enumerate(states)}
    n_s = len(states)
    pass_to, fail_to, reg_id, eff_mult = [0] * n_s, [0] * n_s, [0] * n_s, [0.0] * n_s
    for i, (reg, cl, mask) in enumerate(states):
        if reg == "R":
            reg_id[i], eff_mult[i] = 0, iso_mult["REDUCED"]
            pass_to[i], fail_to[i] = idx[("R", 0, 0)], idx[("N", 0, 1)]
        elif reg == "N":
            reg_id[i], eff_mult[i] = 1, iso_mult["NORMAL"]
            pass_to[i] = idx[("R", 0, 0)] if (cl + 1 >= 10 and mask == 0) else idx[("N", min(cl + 1, 9), (mask << 1) & 0xF)]
            fail_to[i] = idx[("T", 0, 0)] if bin(mask).count("1") >= 1 else idx[("N", 0, ((mask << 1) | 1) & 0xF)]
        else:
            reg_id[i], eff_mult[i] = 2, iso_mult["TIGHTENED"]
            pass_to[i] = idx[("N", 0, 0)] if (cl + 1 >= 5) else idx[("T", cl + 1, 0)]
            fail_to[i] = idx[("T", 0, 0)]
    return states, idx, pass_to, fail_to, reg_id, eff_mult


def load_step2_streams(tdir, iso_machine):
    _, idx, pass_to, fail_to, reg_id, _ = iso_machine
    by_stream = defaultdict(list)
    with open(tdir / "qa_lot_inspections.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["stream_status"] != "ACTIVE":
                continue
            by_stream[r["spec_stream_id"]].append(r)

    records = []
    hist_all_reg_counts = {d: [0, 0, 0] for d in DISCIPLINES}
    hist_all_reg_fails = {d: [0, 0, 0] for d in DISCIPLINES}
    post_lot_counts = {d: 0 for d in DISCIPLINES}
    post_lot_fails = {d: 0 for d in DISCIPLINES}
    fy27_hours = {d: [] for d in DISCIPLINES}
    fy27_tight_flags = {d: [] for d in DISCIPLINES}

    for sid, lots in sorted(by_stream.items()):
        lots.sort(key=lambda r: (int(r["lot_seq"]), r["inspection_date"]))
        disc = lots[0]["discipline"]
        st = idx[("N", 0, 0)]
        pre_n = pre_k = post_n = post_k = 0
        for r in lots:
            dt_s = r["inspection_date"]
            is_post = dt_s >= "2027-01-01"
            is_fy27 = "2026-07-01" <= dt_s <= "2027-06-30"
            n_sp = int(r["specimens_tested"])
            k_def = int(r["nonconforming_specimens"])
            failed = 1 if r["lot_disposition"] == "FAIL" else 0
            rid = reg_id[st]
            hist_all_reg_counts[disc][rid] += 1
            hist_all_reg_fails[disc][rid] += failed
            if is_post:
                post_n += n_sp
                post_k += k_def
                post_lot_counts[disc] += 1
                post_lot_fails[disc] += failed
            else:
                pre_n += n_sp
                pre_k += k_def
            if is_fy27:
                fy27_hours[disc].append(float(r["direct_bench_hours"]))
                fy27_tight_flags[disc].append(1.0 if rid == 2 else 0.0)
            st = fail_to[st] if failed else pass_to[st]
        records.append({
            "spec_stream_id": sid, "discipline": disc,
            "pre_n": pre_n, "pre_k": pre_k, "post_n": post_n, "post_k": post_k,
            "end_state": st,
        })
    return {
        "records": records,
        "hist_all_reg_counts": hist_all_reg_counts,
        "hist_all_reg_fails": hist_all_reg_fails,
        "post_lot_counts": post_lot_counts,
        "post_lot_fails": post_lot_fails,
        "fy27_hours": fy27_hours,
        "fy27_tight_flags": fy27_tight_flags,
    }


def _fit_beta_binomial(k_list, n_list, method="mle"):
    pairs = [(float(k), float(n)) for k, n in zip(k_list, n_list) if n > 0]
    tot_n = sum(n for _, n in pairs)
    m = sum(k for k, _ in pairs) / max(tot_n, 1.0)
    v_obs = sum((n / tot_n) * ((k / n - m) ** 2) for k, n in pairs)
    v_bin = m * (1.0 - m) * sum((1.0 / tot_n) for _, _ in pairs)
    v_true = max(v_obs - v_bin, 1e-5)
    s_mom = max(min(m * (1.0 - m) / v_true - 1.0, 200.0), 1.5)
    a_mom = max(m * s_mom, 0.15)
    b_mom = max((1.0 - m) * s_mom, 1.0)
    if method == "mom":
        return a_mom, b_mom

    def nll(params):
        la, lb = params
        if la < -4.0 or la > 5.0 or lb < -2.0 or lb > 6.5:
            return 1e12
        a, b = math.exp(la), math.exp(lb)
        bl0 = betaln(a, b)
        return -sum(betaln(k + a, n - k + b) - bl0 for k, n in pairs)

    best = nelder_mead_2d(nll, [math.log(a_mom), math.log(b_mom)])
    return math.exp(best[0]), math.exp(best[1])


def _gl_beta_quadrature(alpha, beta_p, n_nodes=24):
    x_gl, w_gl = gauss_legendre(n_nodes)
    nodes, wts = [], []
    bl = betaln(alpha, beta_p)
    for x, w in zip(x_gl, w_gl):
        u = 0.5 * (x + 1.0)
        th = max(1e-7, min(1.0 - 1e-7, u * u))
        lp = (alpha - 1.0) * math.log(th) + (beta_p - 1.0) * math.log(1.0 - th) - bl
        nodes.append(th)
        wts.append(math.exp(max(-700.0, lp)) * 2.0 * u * 0.5 * w)
    s = sum(wts)
    return (nodes, [w / s for w in wts]) if s > 0 else ([alpha / (alpha + beta_p)], [1.0])


def solve_step2(s2_data, sched, iso_machine, mode="golden", fit_method="mle", n_quad=24):
    states, _, pass_to, fail_to, reg_id, eff_mult = iso_machine
    n_s = len(states)
    iso_n, iso_c = sched["iso_n"], sched["iso_c"]
    base_h = sched["base_hours"]
    lots_per_q = sched["lots_per_q"]

    def oc_probs(th):
        t = max(1e-9, min(1.0 - 1e-9, float(th)))
        q = 1.0 - t
        pr = 1.0 - q ** iso_n["REDUCED"]
        pn = 1.0 - (q ** iso_n["NORMAL"]) - iso_n["NORMAL"] * t * (q ** (iso_n["NORMAL"] - 1))
        pt = 1.0 - (q ** iso_n["TIGHTENED"]) - iso_n["TIGHTENED"] * t * (q ** (iso_n["TIGHTENED"] - 1))
        return pr, pn, pt

    def q_tables(pr, pn, pt):
        ps = (pr, pn, pt)
        mult_st = [[0.0, 0.0, 0.0, 0.0] for _ in range(n_s)]
        tight_st = [[0.0, 0.0, 0.0, 0.0] for _ in range(n_s)]
        cur_m = list(eff_mult)
        cur_t = [1.0 if reg_id[i] == 2 else 0.0 for i in range(n_s)]
        for li in range(4 * lots_per_q):
            qi = li // lots_per_q
            for s in range(n_s):
                mult_st[s][qi] += cur_m[s] / lots_per_q
                tight_st[s][qi] += cur_t[s] / lots_per_q
            nxt_m, nxt_t = [0.0] * n_s, [0.0] * n_s
            for s in range(n_s):
                pf = ps[reg_id[s]]
                nxt_m[s] = (1.0 - pf) * cur_m[pass_to[s]] + pf * cur_m[fail_to[s]]
                nxt_t[s] = (1.0 - pf) * cur_t[pass_to[s]] + pf * cur_t[fail_to[s]]
            cur_m, cur_t = nxt_m, nxt_t
        return mult_st, tight_st

    by_disc = defaultdict(list)
    for r in s2_data["records"]:
        by_disc[r["discipline"]].append(r)

    disc_q_hours, disc_q_tight, disc_diag = {}, {}, {}
    for d in DISCIPLINES:
        drecs = by_disc[d]
        n_d = max(len(drecs), 1)
        h0 = base_h[d]
        end_c = [0.0] * n_s
        for r in drecs:
            end_c[r["end_state"]] += 1.0 / n_d
        pre_rate = sum(r["pre_k"] for r in drecs) / max(sum(r["pre_n"] for r in drecs), 1.0)
        post_rate = sum(r["post_k"] for r in drecs) / max(sum(r["post_n"] for r in drecs), 1.0)
        kappa_hat = max(0.7, min(2.5, post_rate / max(pre_rate, 1e-6)))
        disc_diag[d] = {"streams": len(drecs), "pre_defect_rate": pre_rate, "post_defect_rate": post_rate, "shift_mult": kappa_hat}

        if mode == "fy27_flat":
            # Consistent empirical FY2027 (2026-07-01 to 2027-06-30) discipline averages
            mh = sum(s2_data["fy27_hours"][d]) / max(len(s2_data["fy27_hours"][d]), 1)
            mt_sh = sum(s2_data["fy27_tight_flags"][d]) / max(len(s2_data["fy27_tight_flags"][d]), 1)
            disc_q_hours[d] = [mh] * 4
            disc_q_tight[d] = [mt_sh] * 4
            continue

        if mode == "constant_p_markov":
            # Empirical H2 FY2027 (>= 2027-01-01) discipline lot-failure rate plugged homogeneously into all regimes
            p_h2 = s2_data["post_lot_fails"][d] / max(s2_data["post_lot_counts"][d], 1)
            mt, tt = q_tables(p_h2, p_h2, p_h2)
            disc_q_hours[d] = [h0 * sum(end_c[s] * mt[s][qi] for s in range(n_s)) for qi in range(4)]
            disc_q_tight[d] = [sum(end_c[s] * tt[s][qi] for s in range(n_s)) for qi in range(4)]
            continue

        if mode == "pooled_theta_oc":
            mt, tt = q_tables(*oc_probs(post_rate))
            disc_q_hours[d] = [h0 * sum(end_c[s] * mt[s][qi] for s in range(n_s)) for qi in range(4)]
            disc_q_tight[d] = [sum(end_c[s] * tt[s][qi] for s in range(n_s)) for qi in range(4)]
            continue

        if mode == "eb_point_plugin":
            k_all = [r["pre_k"] + r["post_k"] for r in drecs]
            n_all = [r["pre_n"] + r["post_n"] for r in drecs]
            a_h, b_h = _fit_beta_binomial(k_all, n_all, method="mle")
            qm, qt = [0.0] * 4, [0.0] * 4
            for r in drecs:
                th_eb = (a_h + r["pre_k"] + r["post_k"]) / (a_h + b_h + r["pre_n"] + r["post_n"])
                mt, tt = q_tables(*oc_probs(th_eb))
                st = r["end_state"]
                for qi in range(4):
                    qm[qi] += mt[st][qi] / n_d
                    qt[qi] += tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            continue

        if mode == "empirical_regime_p_markov":
            # All-history empirical regime-specific lot-failure rates scaled by discipline H2-to-all lot-failure ratio
            rc, rf = s2_data["hist_all_reg_counts"][d], s2_data["hist_all_reg_fails"][d]
            p_all = sum(rf) / max(sum(rc), 1)
            p_h2 = s2_data["post_lot_fails"][d] / max(s2_data["post_lot_counts"][d], 1)
            ratio = p_h2 / max(p_all, 1e-6)
            pr_s = min(0.75, (rf[0] / max(rc[0], 1)) * ratio)
            pn_s = min(0.75, (rf[1] / max(rc[1], 1)) * ratio)
            pt_s = min(0.85, (rf[2] / max(rc[2], 1)) * ratio)
            mt, tt = q_tables(pr_s, pn_s, pt_s)
            disc_q_hours[d] = [h0 * sum(end_c[s] * mt[s][qi] for s in range(n_s)) for qi in range(4)]
            disc_q_tight[d] = [sum(end_c[s] * tt[s][qi] for s in range(n_s)) for qi in range(4)]
            continue

        # Golden & defensible hierarchical specimen-level posterior integration
        a_pre, b_pre = _fit_beta_binomial(
            [r["pre_k"] for r in drecs], [r["pre_n"] for r in drecs],
            method=("mom" if fit_method == "mom" else "mle"),
        )
        disc_diag[d]["beta_alpha_pre"] = a_pre
        disc_diag[d]["beta_beta_pre"] = b_pre

        if fit_method in ("post_only_mle", "post_only_logit_normal"):
            a_p, b_p = _fit_beta_binomial([r["post_k"] for r in drecs], [r["post_n"] for r in drecs], method="mle")
            if fit_method == "post_only_logit_normal":
                x_gl, w_gl = gauss_legendre(n_quad)
                p_m = a_p / (a_p + b_p)
                p_v = (a_p * b_p) / (((a_p + b_p) ** 2) * (a_p + b_p + 1.0))
                mu_l = math.log(p_m / (1.0 - p_m)) - 0.5 * p_v / ((p_m * (1.0 - p_m)) ** 2) * (1.0 - 2.0 * p_m)
                sd_l = math.sqrt(max(0.25, math.log(1.0 + p_v / (p_m * p_m))))
                nodes, wts = [], []
                for x, w in zip(x_gl, w_gl):
                    z = x * 4.5
                    nodes.append(max(1e-6, min(0.65, 1.0 / (1.0 + math.exp(-(mu_l + sd_l * z))))))
                    wts.append(math.exp(-0.5 * z * z) * w * 4.5)
                sw = sum(wts)
                wts = [w / sw for w in wts]
            else:
                nodes, wts = _gl_beta_quadrature(a_p, b_p, n_nodes=n_quad)
            ntabs = [q_tables(*oc_probs(th)) for th in nodes]
            lw0 = [math.log(max(w, 1e-300)) for w in wts]
            lth = [math.log(th) for th in nodes]
            l1m = [math.log(1.0 - th) for th in nodes]
            qm, qt = [0.0] * 4, [0.0] * 4
            for r in drecs:
                st = r["end_state"]
                pk, pn = r["post_k"], r["post_n"]
                lws = [lw0[i] + pk * lth[i] + (pn - pk) * l1m[i] for i in range(len(nodes))]
                mx = max(lws)
                pws = [math.exp(x - mx) for x in lws]
                spw = sum(pws)
                for i, pw in enumerate(pws):
                    pw /= spw
                    mt, tt = ntabs[i]
                    for qi in range(4):
                        qm[qi] += pw * mt[st][qi] / n_d
                        qt[qi] += pw * tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
        else:
            if fit_method == "logit_normal":
                x_gl, w_gl = gauss_legendre(n_quad)
                p_m = a_pre / (a_pre + b_pre)
                p_v = (a_pre * b_pre) / (((a_pre + b_pre) ** 2) * (a_pre + b_pre + 1.0))
                mu_l = math.log(p_m / (1.0 - p_m)) - 0.5 * p_v / ((p_m * (1.0 - p_m)) ** 2) * (1.0 - 2.0 * p_m)
                sd_l = math.sqrt(max(0.25, math.log(1.0 + p_v / (p_m * p_m))))
                nodes_pre, wts = [], []
                for x, w in zip(x_gl, w_gl):
                    z = x * 4.5
                    nodes_pre.append(max(1e-6, min(0.65, 1.0 / (1.0 + math.exp(-(mu_l + sd_l * z))))))
                    wts.append(math.exp(-0.5 * z * z) * w * 4.5)
                sw = sum(wts)
                wts = [w / sw for w in wts]
            else:
                nodes_pre, wts = _gl_beta_quadrature(a_pre, b_pre, n_nodes=n_quad)
            nodes_post = [max(1e-6, min(0.44, nd * kappa_hat)) for nd in nodes_pre]
            ntabs = [q_tables(*oc_probs(th)) for th in nodes_post]
            lw0 = [math.log(max(w, 1e-300)) for w in wts]
            lp1, l1p1 = [math.log(th) for th in nodes_pre], [math.log(1.0 - th) for th in nodes_pre]
            lp2, l1p2 = [math.log(th) for th in nodes_post], [math.log(1.0 - th) for th in nodes_post]
            qm, qt = [0.0] * 4, [0.0] * 4
            for r in drecs:
                st = r["end_state"]
                k1, n1, k2, n2 = r["pre_k"], r["pre_n"], r["post_k"], r["post_n"]
                lws = [
                    lw0[i] + k1 * lp1[i] + (n1 - k1) * l1p1[i] + k2 * lp2[i] + (n2 - k2) * l1p2[i]
                    for i in range(len(nodes_pre))
                ]
                mx = max(lws)
                pws = [math.exp(x - mx) for x in lws]
                spw = sum(pws)
                for i, pw in enumerate(pws):
                    pw /= spw
                    mt, tt = ntabs[i]
                    for qi in range(4):
                        qm[qi] += pw * mt[st][qi] / n_d
                        qt[qi] += pw * tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt

    h_q, tight_q = {}, {}
    for qi, q in enumerate(QUARTERS):
        w = sched["q_disc_mix"][q]
        h_q[q] = sum(w[di] * disc_q_hours[d][qi] for di, d in enumerate(DISCIPLINES))
        tight_q[q] = sum(w[di] * disc_q_tight[d][qi] for di, d in enumerate(DISCIPLINES))
    return {"h_q": h_q, "tight_q": tight_q, "disc_q_hours": disc_q_hours, "disc_q_tight": disc_q_tight, "diag": disc_diag}


# ---------------------------------------------------------------------------
# Step 3: Empirical Coupled 4-Bench Fork-Join & Blackout Queue Replay
# ---------------------------------------------------------------------------
def load_step3_empirical(tdir):
    camps = {}
    fy27_day_camps = defaultdict(set)
    q_exp_counts = {q: [0, 0] for q in ("Q1", "Q2", "Q3", "Q4")}
    q_sub_hrs = {q: [[], []] for q in ("Q1", "Q2", "Q3", "Q4")}

    with open(tdir / "bench_queue_events.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cid = r["campaign_id"]
            qt = r["fiscal_quarter"].split("-")[1]
            is_exp = 1 if r["priority_class"] == "EMERGENCY_EXPEDITE" else 0
            sh = float(r["sublot_direct_hours"])
            q_sub_hrs[qt][is_exp].append(sh)
            if cid not in camps:
                camps[cid] = {"qt": qt, "is_exp": is_exp, "benches": set()}
                q_exp_counts[qt][is_exp] += 1
            camps[cid]["benches"].add(r["discipline"])
            if r["fiscal_year"] == "FY27":
                fy27_day_camps[r["arrival_date"]].add(cid)

    # Empirical kit-size probabilities k in {1, 2, 3, 4}
    k_cnt = [0, 0, 0, 0]
    for c in camps.values():
        k_cnt[min(4, max(1, len(c["benches"]))) - 1] += 1
    tot_c = sum(k_cnt)
    kit_probs = tuple(x / tot_c for x in k_cnt)

    # Empirical FY27 daily wave weights
    sorted_days = sorted(fy27_day_camps.keys())
    daily_c = [float(len(fy27_day_camps[d])) for d in sorted_days]
    mean_c = sum(daily_c) / max(len(daily_c), 1)
    wave_weights = [x / mean_c for x in daily_c]

    # Empirical quarterly expedite shares & service-time multipliers + Gamma shape
    exp_share = {}
    exp_mult = {}
    shapes = []
    for qt in ("Q1", "Q2", "Q3", "Q4"):
        q_key = "FY28-" + qt
        n0, n1 = q_exp_counts[qt]
        exp_share[q_key] = n1 / max(n0 + n1, 1)
        m0 = sum(q_sub_hrs[qt][0]) / max(len(q_sub_hrs[qt][0]), 1)
        m1 = sum(q_sub_hrs[qt][1]) / max(len(q_sub_hrs[qt][1]), 1)
        exp_mult[q_key] = m1 / max(m0, 1e-6)
        v0 = sum((x - m0) ** 2 for x in q_sub_hrs[qt][0]) / max(len(q_sub_hrs[qt][0]), 1)
        if v0 > 0:
            shapes.append((m0 * m0) / v0)

    gamma_shape = sum(shapes) / max(len(shapes), 1)
    return {
        "kit_probs": kit_probs,
        "wave_weights": wave_weights,
        "base_camps_per_day": mean_c,
        "exp_share": exp_share,
        "exp_mult": exp_mult,
        "gamma_shape": gamma_shape,
    }


def _presample_scenarios(q_name, emp, sched, sim_seed, n_reps, block_len):
    n_days = sched["roster"][q_name]["business_days"]
    disc_w = sched["q_disc_mix"][q_name]
    exp_sh = emp["exp_share"][q_name]
    exp_ml = emp["exp_mult"][q_name]
    g_shape = emp["gamma_shape"]
    wave_w = emp["wave_weights"]
    n_wave = len(wave_w)
    kit_p = emp["kit_probs"]
    base_rate = emp["base_camps_per_day"]

    rng_w = random.Random(sim_seed + 777)
    rng_j = random.Random(sim_seed)
    scenarios = []
    for _ in range(n_reps):
        if block_len > 1:
            day_w = []
            while len(day_w) < n_days:
                st = rng_w.randint(0, n_wave - 1)
                for j in range(min(block_len, n_days - len(day_w))):
                    day_w.append(wave_w[(st + j) % n_wave])
            mw = sum(day_w) / n_days
            day_w = [x / mw for x in day_w]
        else:
            day_w = [1.0] * n_days
        days_arr, tot_u, cid = [], 0.0, 0
        for d in range(n_days):
            n_arr = poisson_draw(rng_j, base_rate * day_w[d])
            dj = []
            for _ in range(n_arr):
                is_exp = rng_j.random() < exp_sh
                k_sub = sample_discrete(rng_j, kit_p) + 1
                if k_sub == 4:
                    benches = (0, 1, 2, 3)
                elif k_sub == 1:
                    benches = (sample_discrete(rng_j, disc_w),)
                else:
                    benches = tuple(sample_without_replacement(rng_j, k_sub, disc_w))
                mult = exp_ml if is_exp else 1.0
                sh = tuple(rng_j.gammavariate(g_shape, mult / g_shape) for _ in benches)
                tot_u += sum(sh)
                dj.append((cid, is_exp, benches, sh))
                cid += 1
            days_arr.append(dj)
        scenarios.append((days_arr, cid, tot_u))
    return scenarios


def _eval_p90(scenarios, target_hrs, q_name, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break="fifo"):
    rp = sched["roster"][q_name]
    n_days, hpd = rp["business_days"], rp["shift_hours"]
    n_ded = list(rp["n_ded"])
    n_fab = rp["n_float_ab"] + (extra_blocks * rp["block_add_ab"] if use_xt else 0)
    n_fcd = rp["n_float_cd"] + (extra_blocks * rp["block_add_cd"] if use_xt else 0)
    if not use_xt and extra_blocks > 0:
        aa, ab = rp["block_add_ab"], rp["block_add_cd"]
        n_ded[0] += extra_blocks * (aa // 2)
        n_ded[1] += extra_blocks * (aa - aa // 2)
        n_ded[2] += extra_blocks * (ab - ab // 2)
        n_ded[3] += extra_blocks * (ab // 2)
    if not use_xt:
        n_ded[0] += n_fab // 2
        n_ded[1] += n_fab - n_fab // 2
        n_ded[2] += n_fcd - n_fcd // 2
        n_ded[3] += n_fcd // 2
        n_fab = n_fcd = 0

    cap_ded = [[n_ded[b] * hpd for b in range(4)] for _ in range(n_days)]
    cap_fab = [n_fab * hpd] * n_days
    cap_fcd = [n_fcd * hpd] * n_days
    if use_bo:
        for d0, d1, discs, drop_d, drop_f in sched["blackouts"][q_name]:
            for day in range(d0, d1):
                for b in discs:
                    cap_ded[day][b] *= (1.0 - drop_d)
                if 1 in discs:
                    cap_fab[day] *= (1.0 - drop_f)
                if 2 in discs:
                    cap_fcd[day] *= (1.0 - drop_f)

    p90s = []
    for days_arr, n_camps, tot_u in scenarios:
        h_scale = target_hrs / max(tot_u, 1e-6)
        q_hi, q_lo = [deque() for _ in range(4)], [deque() for _ in range(4)]
        backlog = [0.0, 0.0, 0.0, 0.0]
        if coupled_fj:
            c_arr, c_left, c_done = [0] * n_camps, [0] * n_camps, [float(n_days + 10)] * n_camps
        else:
            sub_ta = []
        for day in range(n_days):
            for cid, is_exp, benches, sub_hrs in days_arr[day]:
                if coupled_fj:
                    c_arr[cid] = day
                    c_left[cid] = len(benches)
                to_hi = anti_spt and is_exp
                for bi, uh in zip(benches, sub_hrs):
                    sh = uh * h_scale
                    backlog[bi] += sh
                    item = [cid if coupled_fj else day, sh]
                    (q_hi[bi] if to_hi else q_lo[bi]).append(item)
            avail = list(cap_ded[day])
            if cap_fab[day] > 0.0:
                tot_ab = backlog[0] + backlog[1]
                s0 = (backlog[0] / tot_ab) if tot_ab > 1e-9 else 0.5
                avail[0] += cap_fab[day] * s0
                avail[1] += cap_fab[day] * (1.0 - s0)
            if cap_fcd[day] > 0.0:
                tot_cd = backlog[2] + backlog[3]
                s2 = (backlog[2] / tot_cd) if tot_cd > 1e-9 else 0.5
                avail[2] += cap_fcd[day] * s2
                avail[3] += cap_fcd[day] * (1.0 - s2)
            for b in range(4):
                rem = avail[b]
                if rem <= 1e-9 or (not q_hi[b] and not q_lo[b]):
                    continue
                tot_b, used = rem, 0.0
                for dq in (q_hi[b], q_lo[b]):
                    if tie_break == "edd" and len(dq) > 1:
                        lst = sorted(dq, key=lambda x: x[1])
                        dq.clear()
                        dq.extend(lst)
                    while dq and rem > 1e-9:
                        head = dq[0]
                        sh = head[1]
                        if sh <= rem:
                            dq.popleft()
                            rem -= sh
                            backlog[b] = max(0.0, backlog[b] - sh)
                            used += sh / tot_b
                            if coupled_fj:
                                cid = head[0]
                                c_left[cid] -= 1
                                if c_left[cid] == 0:
                                    c_done[cid] = day + min(1.0, used)
                            else:
                                ad = head[0]
                                if 5 <= ad <= 56:
                                    sub_ta.append((day + min(1.0, used)) - ad)
                        else:
                            head[1] = sh - rem
                            backlog[b] = max(0.0, backlog[b] - rem)
                            rem = 0.0
        if coupled_fj:
            ta = [
                (c_done[c] - c_arr[c]) if c_left[c] == 0 else ((n_days - c_arr[c]) + 2.5)
                for c in range(n_camps) if 5 <= c_arr[c] <= 56
            ]
            if ta:
                p90s.append(percentile(ta, 90))
        else:
            for b in range(4):
                for dq in (q_hi[b], q_lo[b]):
                    for ad, _ in dq:
                        if 5 <= ad <= 56:
                            sub_ta.append((n_days - ad) + 2.5)
            if sub_ta:
                p90s.append(percentile(sub_ta, 90))
    return sum(p90s) / max(len(p90s), 1)


def _solve_cap(scenarios, q_name, sched, extra_blocks=0, **kw):
    rp = sched["roster"][q_name]
    nom_t = sum(rp["n_ded"]) + rp["n_float_ab"] + rp["n_float_cd"] + extra_blocks * (rp["block_add_ab"] + rp["block_add_cd"])
    nom_h = nom_t * rp["business_days"] * rp["shift_hours"]
    lo, hi = 0.54 * nom_h, 0.98 * nom_h
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        if _eval_p90(scenarios, mid, q_name, sched, extra_blocks=extra_blocks, **kw) <= 5.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def solve_step3(emp, sched, mode="golden", sim_seed=DEFAULT_SIM_SEED, block_len=5, tie_break="fifo", n_reps=30):
    c0, dc, p90_bench = {}, {}, 0.0
    for qi, q in enumerate(QUARTERS):
        rp = sched["roster"][q]
        nom0 = (sum(rp["n_ded"]) + rp["n_float_ab"] + rp["n_float_cd"]) * rp["business_days"] * rp["shift_hours"]
        blk_nom = (rp["block_add_ab"] + rp["block_add_cd"]) * rp["business_days"] * rp["shift_hours"]
        bo_loss = 0.0
        for d0, d1, discs, drop_d, drop_f in sched["blackouts"][q]:
            bo_days = d1 - d0
            bo_loss += bo_days * rp["shift_hours"] * (
                sum(rp["n_ded"][b] * drop_d for b in discs)
                + (rp["n_float_ab"] * drop_f if 1 in discs else 0.0)
                + (rp["n_float_cd"] * drop_f if 2 in discs else 0.0)
            )
        net_nom0 = nom0 - bo_loss

        if mode == "static_util":
            c0[q], dc[q] = 0.90 * net_nom0, 0.90 * blk_nom
            if q == "FY28-Q3":
                p90_bench = 1.65 * (Q3_BENCHMARK_LOAD_HRS / c0[q])
        elif mode == "per_bench_mgc":
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, 1)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=False, anti_spt=False, use_bo=False, use_xt=True)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=False, anti_spt=False, use_bo=False, use_xt=True)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=False, anti_spt=False, use_bo=False, use_xt=True)
        elif mode == "iid_fifo_fork_join":
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, 1)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=False, use_bo=False, use_xt=True)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=True, anti_spt=False, use_bo=False, use_xt=True)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=False, use_bo=False, use_xt=True)
        elif mode == "siloed_no_cross_training":
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, block_len)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=False)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=False)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=False)
        else:
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, block_len)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break=tie_break)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break=tie_break)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break=tie_break)
    return {"c_eff0": c0, "dc_block": dc, "q3_p90_bench": p90_bench}


def run_forecast(tdir, sim_seed=DEFAULT_SIM_SEED):
    tdir = Path(tdir)
    sched = load_schedules(tdir)
    g1 = build_step1_graph(tdir)
    s1 = resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="local_search")
    assert s1["conflict_rate"] == 0.0, "Non-zero custody conflict rate in golden facility partition!"

    iso_m = build_iso_machine(sched["iso_mult"])
    s2_raw = load_step2_streams(tdir, iso_m)
    s2 = solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="mle", n_quad=24)

    s3_emp = load_step3_empirical(tdir)
    s3 = solve_step3(s3_emp, sched, mode="golden", sim_seed=sim_seed, block_len=5, tie_break="fifo", n_reps=30)

    Z_q, blocks, demand = {}, {}, {}
    for q in QUARTERS:
        demand[q] = s1["A_q"][q] * s2["h_q"][q]
        z = (demand[q] - s3["c_eff0"][q]) / s3["dc_block"][q]
        Z_q[q] = z
        blocks[q] = 0 if z < 0.0 else (1 if z < 1.0 else 2)

    return {
        "step1": s1,
        "step2": s2,
        "step3": s3,
        "step3_empirical": {
            "kit_probs": s3_emp["kit_probs"],
            "base_camps_per_day": s3_emp["base_camps_per_day"],
            "exp_share": s3_emp["exp_share"],
            "exp_mult": s3_emp["exp_mult"],
            "gamma_shape": s3_emp["gamma_shape"],
        },
        "demand_hrs": demand,
        "Z_q": Z_q,
        "blocks": blocks,
        "total_blocks": sum(blocks.values()),
        "sim_seed": sim_seed,
    }


def main():
    ap = argparse.ArgumentParser(description="Redrock FY2028 accredited workload & technician block forecast.")
    ap.add_argument("--target", default="target", help="Path to directory containing Redrock input pack files.")
    ap.add_argument("--seed", type=int, default=DEFAULT_SIM_SEED, help="CRN simulation seed (default 202905).")
    ap.add_argument("--json-out", default="", help="Optional JSON output path.")
    args = ap.parse_args()

    res = run_forecast(args.target, sim_seed=args.seed)
    print("Redrock Accredited Testing and Metrology Cooperative -- FY2028 Forecast Summary (seed=%d)" % args.seed)
    print("  Step 1 Active Physical Facilities : %d (custody conflict rate %.3f)" % (
        res["step1"]["active_sites"], res["step1"]["conflict_rate"]))
    print("  Step 1 FY28-Q1 Scheduled Campaigns: %.0f" % res["step1"]["A_q"]["FY28-Q1"])
    print("  Step 2 FY28-Q2 TIGHTENED Share    : %.2f%%" % (100.0 * res["step2"]["tight_q"]["FY28-Q2"]))
    print("  Step 2 FY28-Q3 Direct Bench-Hours : %.2f hrs/campaign" % res["step2"]["h_q"]["FY28-Q3"])
    print("  Step 3 FY28-Q3 Baseline SLA Cap   : %.0f direct hrs" % res["step3"]["c_eff0"]["FY28-Q3"])
    print("  Step 3 FY28-Q3 P90 @ 8,600 hrs    : %.2f business days" % res["step3"]["q3_p90_bench"])
    print("  Quarterly Commitments (Q1..Q4)    :", tuple(res["blocks"][q] for q in QUARTERS), "-> Total:", res["total_blocks"], "blocks")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
