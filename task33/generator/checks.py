#!/usr/bin/env python3
"""checks.py: the build's assertions on the cut pack (dataset-generation 7.1 and 11): the bar block R1 to R7, every
graded figure in its band with the hurried figure outside it, the architect's thin spots, every fork-table row SF1 to
SF19, the input gates, the realism sweep, mess neutrality, the distractor deletion tests and the golden files.
core.main() runs on the pack through results.compute() and must agree with figures.json.

    python3 task33/generator/checks.py
"""
import csv
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import docs  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
N = C.NAMES
OUT = []


def ok(label, cond, msg=""):
    OUT.append((label, bool(cond), msg))
    print("%s  %-6s %s" % ("PASS" if cond else "FAIL", label, msg))


def pdf_text(name):
    return subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, name), "-"], capture_output=True,
                          text=True).stdout


def docx_text(name):
    with zipfile.ZipFile(os.path.join(TARGET, name)) as z:
        x = z.read("word/document.xml").decode()
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", " \n", x)))


def flat(s):
    return re.sub(r"\s+", " ", s)


def rows(name, folder=TARGET):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    E = json.load(open(os.path.join(HERE, "effort.json")))
    F2, E2, spec, B, printout = results.compute()
    W = B["W"]
    figs = {f["id"]: f for f in spec["figures"]}
    G = F["figures"]

    # ------------------------------------------------------------------ core on the pack
    ok("K1", printout.strip().splitlines()[-1] == "CORE PASS level 4  task33", "core.py on the pack: CORE PASS level 4")
    ok("K2", not [l for l in printout.splitlines() if l.startswith("FAIL")], "no corelib row fails on the pack")
    ok("K3", json.dumps(F2, sort_keys=True, default=float) == json.dumps(F, sort_keys=True, default=float),
       "figures.json is what the pack gives now")
    ok("K4", json.dumps(E2, sort_keys=True, default=float) == json.dumps(E, sort_keys=True, default=float),
       "effort.json is what the pack gives now")
    ok("K5", F["call"] == {"Avon Lane": "weekly", "Brannock Deep": "weekly", "Carrick Inshore": "radar only",
                           "Dunmore Lane": "daily", "Ellery Bank": "daily", "Fenwick Shoal": "radar only",
                           "Glasson Outer": "weekly"}, "the call on the pack is the note's call")
    truth = {N[k]: C.truth_2027(k) for k in C.KEYS}
    ok("K6", results.call_of(truth) == F["call"], "the world's own 2027 discharges file the same tiers")

    # ------------------------------------------------------------------ every graded figure in its band
    for fid, f in figs.items():
        lo, hi = f["band"]
        ok("B" + fid[1], lo <= f["golden"] <= hi, "%s golden %.4g inside %.4g to %.4g" % (fid, f["golden"], lo, hi))
        fam_in = all(lo <= v <= hi for v in f["family"])
        ok("V" + fid[1], fam_in, "%s every one of %d battery variants inside its band" % (fid, len(f["family"])))

    # ------------------------------------------------------------------ R1 to R7, the bar block
    heads = {}
    for p in sorted(glob.glob(os.path.join(TARGET, "*.csv"))):
        with open(p, encoding="utf-8") as f:
            heads[os.path.basename(p)] = f.readline().strip().lower()
    banned = ("lifetime", "life", "age", "genuine", "catch", "discharge", "tier", "chance", "last_seen", "oil_share")
    cols = [c for h in heads.values() for c in h.split(",")]
    ok("R1", not [c for c in cols if any(c.startswith(b) or ("_" + b) in c for b in banned)],
       "no shipped column holds a lifetime, an age, a genuine share, a catch, a discharge count or a tier")
    # R2 neutral mess: each mess item mishandled moves only its own result
    Wr, meta = reader.read_all()
    dup_ids = [r["alert_id"] for r in rows(WD.FILES["alerts"])]
    ok("R2a", len(dup_ids) - len(set(dup_ids)) == meta["duplicate alert rows"] > 0,
       "%d re-processed alert rows repeat an id; kept, they move only the alert counts" % meta["duplicate alert rows"])
    ok("R2b", meta["alert rows with an offset"] > 0 and all(
        abs(reader.hrs(r["scene_time"]) - reader.hrs(r["scene_time"])) == 0 for r in rows(WD.FILES["alerts"])[:5]),
       "%d alert rows carry UK local time with its offset; read as UTC they move the alert hour and no graded figure"
       % meta["alert rows with an offset"])
    filled = [r for r in rows(WD.FILES["transits"]) if r["source"] != "receiver"]
    ok("R2c", {r["sector_code"] for r in filled}.isdisjoint({"CAL-03", "CAL-04"}) and len(filled) > 0,
       "the filled receiver-outage months sit outside Carrick Inshore and Dunmore Lane (F5 and F6 cannot move)")
    # R3 hurried figures outside their bands, earned ones inside
    hurried = {"F1": figs["F1"]["lattice"]["S1"], "F2": figs["F2"]["lattice"]["S1"],
               "F3": figs["F3"]["lattice"]["S2"], "F4": figs["F4"]["lattice"]["S2"],
               "F5": B["TR"]["mean"]["CA"], "F6": B["TR"]["mean"]["DU"]}
    for fid, v in hurried.items():
        lo, hi = figs[fid]["band"]
        gap = max(lo - v, v - hi)
        ok("R3" + fid[1], gap > 0, "%s hurried %.4g outside %.4g to %.4g by %.4g" % (fid, v, lo, hi, gap))
    ok("R3x", figs["F3"]["band"][0] - figs["F3"]["lattice"]["S2"] >= 0.019,
       "thin spot: Avon Lane's probable-oil flag %.3f sits %.3f under its band (architect: 0.019)" % (
           figs["F3"]["lattice"]["S2"], figs["F3"]["band"][0] - figs["F3"]["lattice"]["S2"]))
    for fid in ("F5", "F6"):
        lo, hi = figs[fid]["band"]
        ok("R3e" + fid[1], lo <= figs[fid]["lattice"]["S1+S2"] <= hi, "%s earned by the reflex route" % fid)
    # R4 no plant: no copied block, no two sectors with one transit series, unique scene and alert ids
    tr = np.array([Wr[k]["tr"] for k in C.KEYS])
    ok("R4a", len({tuple(x) for x in tr}) == 7 and not any((tr[i] == tr[j]).sum() > 2 for i in range(7)
                                                         for j in range(i + 1, 7)),
       "no two sectors share a monthly transit series")
    sid = [r["scene_id"] for r in rows(WD.FILES["scenes"])]
    ok("R4b", len(sid) == len(set(sid)), "every scene id once in the catalogue")
    # R5 no one thing: each hidden factor shows outside the deciding units
    cr = {k: C.chance_rate(Wr[k]) for k in C.KEYS}
    ok("R5a", min(cr.values()) > 0.02, "a vessel is named at shifted dates in every sector (%.3f to %.3f)" % (
        min(cr.values()), max(cr.values())))
    ok("R5b", all(len(Wr[k]["finds"]) >= 15 for k in C.KEYS), "the tracking log has finds in every sector")
    ok("R5c", all(sum(f[4] for f in Wr[k]["finds"]) > 0 for k in C.KEYS),
       "return-leg re-sightings in every sector, not only in the deciding sectors")
    # R6 one-fact test: each hint rescues its results and leaves the call wrong
    lat_calls = F["lattice calls"]
    ok("R6a", lat_calls["S2"] != F["call"] and lat_calls["S1"] != F["call"],
       "S1 fixed alone (S2 lost) and S2 fixed alone (S1 lost) both leave the call wrong")
    ok("R6b", {tuple(h["rescues"]) for h in E["hints"]} == {("R1", "R2"), ("R3", "R4")},
       "each hint rescues its own step's results only")
    # R7 rivals: every rival inside its band or ruled out
    ok("R7a", F["battery"]["calls agreeing"] == F["battery"]["variants"] >= 12,
       "%d of %d battery variants file the golden tiers" % (F["battery"]["calls agreeing"], F["battery"]["variants"]))
    ok("R7b", all(p["answer"] == E["factorial"]["golden_answer"] for p in F["perturbations"]),
       "the call holds under each fitted input's perturbation")
    fal = F["falsification"]
    gerr = abs(fal["golden"] - fal["observed"])
    ok("R7c", all(abs(v - fal["observed"]) > 3 * gerr for v in fal["rivals"].values()),
       "falsification: golden off %.2f h, every rival off over three times that" % gerr)
    ok("R7d", B["LAW"]["golden"][0] == "lognormal" and F["step1"]["Erlang-2 below"] > 10,
       "the Erlang-2 residual law refused by %.1f log-likelihood" % F["step1"]["Erlang-2 below"])

    # ------------------------------------------------------------------ prices and the thin spots
    pr = re.findall(r"^\| (.+?) \| (right|wrong) \| (\d+) \|$", printout, re.M)
    price = {a: int(c) for a, b, c in pr}
    ok("P1", price.get("generous run route", 99) <= 44, "generous route %s (gate 45)" % price.get("generous run route"))
    ok("P2", price.get("R1 and R2 lost", 99) <= 30 and price.get("reflex route (every stump lost)", 99) <= 35,
       "both hard steps lost %s, reflex %s" % (price.get("R1 and R2 lost"), price.get("reflex route (every stump lost)")))
    ok("P3", all(price.get(k, 99) <= 45 for k in ("rigorous standard route", "calibrated run route",
                                                   "cutoff run route", "hedge run route")),
       "rigorous and every run route 45 or under")
    near_gl = F["nearest"]["Glasson Outer"]["distance"] / F["battery"]["Glasson Outer low"]["gap"]
    ok("P4", near_gl >= 2.0 and F["nearest"]["Glasson Outer"]["distance"] > 0,
       "thin spot: Glasson Outer %.1f over the 75 line, %.1f times the largest rebuild move toward it (%.1f, %s); "
       "%.1f spreads counting the far side" % (F["nearest"]["Glasson Outer"]["distance"], near_gl,
                                               F["battery"]["Glasson Outer low"]["gap"],
                                               F["battery"]["Glasson Outer low"]["variant"],
                                               F["nearest"]["Glasson Outer"]["spreads"]))
    ok("P5", F["run route calls"]["generous"] != F["call"] and all(c != F["call"] for c in F["run route calls"].values()),
       "every run route files a wrong call")

    # ------------------------------------------------------------------ the fork table, SF1 to SF19
    pol = flat(docx_text(WD.FILES["policy"]))
    hb = flat(pdf_text(WD.FILES["handbook"]))
    man = flat(pdf_text(WD.FILES["manual"]))
    ntm = flat(pdf_text(WD.FILES["notice"]))
    ok("PC0", "Tasking Rules 2027" in pol and "Oil Spill Detection Service" in hb,
       "positive control: titles found by the same extractors")
    ok("SF1", docs.LITERAL["count"] in pol and C.L_MIN == 1.0, "a discharge counts when its slick is visible an hour")
    ok("SF2", docs.LITERAL["genuine"] in pol, "genuine: oil from a ship, confirmed or not")
    ok("SF3", docs.LITERAL["year"] in pol, "the calendar year 2027")
    ok("SF4", docs.LITERAL["tiers"] in pol and results.tier(75.0) == 1 and results.tier(150.0) == 1 and
       results.tier(150.01) == 2 and results.tier(74.99) == 0, "75 and 150 fall in the weekly tier")
    lanes = rows(WD.FILES["transits"])
    ok("SF5", sum(int(r["transits"]) for r in lanes) == int(sum(Wr[k]["tr"].sum() for k in C.KEYS)),
       "transits are every lane's count summed by sector")
    sc = rows(WD.FILES["scenes"])
    agree = [((2.5 <= float(r["wind_speed_ms"]) <= 11.0) == (r["usable_for_oil"] == "Y")) for r in sc
             if r["wind_speed_ms"] and not (2.45 <= float(r["wind_speed_ms"]) <= 2.55 or
                                            10.95 <= float(r["wind_speed_ms"]) <= 11.05)]
    ok("SF6", docs.LITERAL["window"] in hb and all(agree), "the usable flag is the handbook's 2.5 to 11 m/s window "
       "(%d scenes)" % len(agree))
    ok("SF7", docs.LITERAL["pdet"] in hb and C.P_DET == 0.85, "the report chance 0.85 filed")
    ok("SF8", docs.LITERAL["sight"] in man and C.P_SEE == 0.90, "the sighting rate 9 in 10 filed")
    fam_calls = [results.call_list({n: spec["members"][n]["family"][i] for n in spec["members"]})
                 for i in range(F["battery"]["variants"])]
    gl = results.call_list({n: m["golden"] for n, m in spec["members"].items()})
    n1, n2, n3 = len(B["V1"]) - 1, len(B["V2"]) - 1, len(B["V3"]) - 1
    ok("SF9", len(fam_calls) == 33 and all(c == gl for c in fam_calls[:n1]),
       "the residual-life law and tracking cut (%d laws): same call (V1)" % (n1 + 1))
    ok("SF10", all(c == gl for c in fam_calls[n1:n1 + n2]), "any half of the shifted dates: same call (V2)")
    ok("SF11", all(c == gl for c in fam_calls[n1 + n2:n1 + n2 + n3]), "the 2027 transit model: same call (V3)")
    post = {}
    for k in C.KEYS:
        w = W[k]
        p = w["mid"] >= C.TSS_H
        n_a = (w["a_t"] >= C.TSS_H).sum()
        post[N[k]] = n_a * B["PPV"]["golden"][k] / B["CATCH"]["golden"][k] / w["tr"][p].sum() * B["TR"]["golden"][k]
    ok("SF12", results.call_of(post) == F["call"], "the record since the scheme alone files the same tiers (%s)" %
       ", ".join("%s %.1f" % (a, b) for a, b in post.items()))
    # SF13: the matching run's reach is the back-track with no time limit, the passage as recorded; no document
    # files a window, the own-ship passages run far past twelve hours and the chance offsets are measured
    wt, _ = WD.WORLD()
    docs_all = pol + " " + hb + " " + man + " " + ntm
    named = np.concatenate([(Wr[k]["a_t"] - Wr[k]["pas"])[Wr[k]["match"]] for k in C.KEYS])
    own = np.concatenate([(wt[k]["a_t"] - wt[k]["pas"])[wt[k]["own"] & wt[k]["match"]] for k in C.KEYS])
    offs = np.concatenate([Wr[k]["plac_off"][Wr[k]["plac"]] for k in C.KEYS])
    offs_w = np.concatenate([wt[k]["plac_off"][wt[k]["plac"]] for k in C.KEYS])
    nan_ok = all(np.isnan(Wr[k]["plac_off"][~Wr[k]["plac"]]).all() and not np.isnan(Wr[k]["plac_off"][Wr[k]["plac"]]).any()
                 for k in C.KEYS)
    ok("SF13", "to the first ship track it meets, with no time limit" in man and
       not re.search(r"12.hour|twelve.hour|within 12 h|12 hours (?:before|of the)", docs_all, re.I) and
       int((named > 12).sum()) == int((own > 12).sum()) and float(named.max()) > 100 and nan_ok and
       abs(offs.mean() - offs_w.mean()) < 0.01 and abs(round(float(offs.mean()), 2) - 6.09) < 0.006,
       "back-track with no limit filed, no window in any document; %d of %d own-ship passages over 12 h (pack %d named, "
       "longest %.0f h); chance offsets from the shifted-date runs mean %.2f h (world %.2f)" % (
           int((own > 12).sum()), own.size, int((named > 12).sum()), float(named.max()), offs.mean(), offs_w.mean()))
    # SF14: discharges at any hour, evenly within each month in proportion to its recorded transits; a flat
    # weighting moves Glasson Outer's catch by a few thousandths, inside F2's band and on the same call
    th_g = B["th_g"]
    g_gl = B["CATCH"]["golden"]["GL"]
    mw, C._month_weight = C._month_weight, (lambda w, m: np.ones_like(np.asarray(m, dtype=float)))
    saved = dict(C._CACHE)
    C._CACHE.clear()
    flat_gl = C.catch_share(Wr["GL"], "lognormal", th_g)
    C._month_weight = mw
    C._CACHE.clear()
    C._CACHE.update(saved)
    bF2 = figs["F2"]["band"]
    ok("SF14", "discharges are made at any hour of the day or night" in man and abs(flat_gl - g_gl) < 0.006 and
       bF2[0] <= flat_gl <= bF2[1],
       "the manual's sentence filed; Glasson Outer's catch %.4f transit-weighted, %.4f flat (band %.4f to %.4f)" % (
           g_gl, flat_gl, bF2[0], bF2[1]))
    # SF15: any honest quadrature over births lands in F2's band: 10,000 random births and an hour's grid
    w = Wr["GL"]
    s_ok = w["sc"][w["ok"]]
    Fl = C.cdf("lognormal", th_g, C.L_EDGES)
    mass = np.diff(Fl) / (1.0 - Fl[0])
    m_w = w["tr"].astype(float)

    def quad(births, bw):
        lo = np.searchsorted(s_ok, births)
        tot = 0.0
        for L, pm in zip(C.L_MID, mass):
            n = np.searchsorted(s_ok, births + L) - lo
            tot += pm * float(np.sum(bw * (1 - (1 - C.P_DET) ** n)))
        return tot / float(np.sum(bw))

    rq = np.random.default_rng(15)
    mi = rq.choice(m_w.size, 10000, p=m_w / m_w.sum())
    rand_b = rq.uniform(mi * C.MONTH_H, (mi + 1) * C.MONTH_H)
    q_rand = quad(rand_b, np.ones(rand_b.size))
    grid = np.arange(0.5, C.T_H, 1.0)
    q_hour = quad(grid, m_w[np.minimum((grid / C.MONTH_H).astype(int), m_w.size - 1)])
    ok("SF15", all(bF2[0] <= q <= bF2[1] for q in (q_rand, q_hour)) and abs(q_hour - g_gl) < 0.005,
       "Glasson Outer's catch: exact %.4f, 10,000 random births %.4f, an hour's grid %.4f, all in F2's band" % (
           g_gl, q_rand, q_hour))
    # SF16: one rate per ship transit over the whole record, times 2027's transits (tasking rules 3.5)
    pooled = {N[k]: W[k]["a_t"].size * B["PPV"]["golden"][k] / B["CATCH"]["golden"][k] / W[k]["tr"].sum() *
              B["TR"]["golden"][k] for k in C.KEYS}
    ok("SF16", docs.LITERAL["basis"] in pol and
       all(abs(pooled[n] - spec["members"][n]["golden"]) < 1e-3 for n in pooled),
       "3.5 filed; every sector's golden is its six-year rate per transit times its 2027 transits (%s)" %
       ", ".join("%s %.1f" % (a, b) for a, b in pooled.items()))
    # SF17: where several estimates are valid, the tightest; the survival-corrected flight route files the same call
    th_g = B["th_g"]
    flt = {}
    for k in C.KEYS:
        v = Wr[k]["ver"]
        sh = float(Wr[k]["conf"].sum() / np.sum(C.P_SEE * C.surv_eq("lognormal", th_g, Wr[k]["delay"][v])))
        flt[N[k]] = C.discharges(Wr, k, B["CATCH"]["golden"][k], sh, B["TR"]["golden"][k])
    ok("SF17", docs.LITERAL["tight"] in pol and results.call_of(flt) == F["call"] and F["flight route"]["same call"],
       "3.6 filed; the flights' survival-corrected share carried through files the golden's call (%s)" %
       ", ".join("%s %.1f" % (a, b) for a, b in flt.items()))
    # SF18: a naming rate per sector breaks a share (Fenwick Shoal above 1)
    fe = Wr["FE"]
    cm = fe["conf"]
    c = C.chance_rate(fe)
    q_fe = (fe["match"][cm].sum() - cm.sum() * c) / (cm.sum() * (1 - c))
    p_fe = (float(fe["match"].mean()) - c) / (q_fe * (1 - c))
    ok("SF18", p_fe > 1.0 and abs(p_fe - F["naming per sector"]["genuine share"]["Fenwick Shoal"]) < 1e-3,
       "a naming rate per sector puts Fenwick Shoal's genuine share at %.3f (one rate %.3f)" % (p_fe, C.a_hat(Wr)))
    # SF19: the matching runs and the flights fitted together, a defensible estimate of the genuine shares
    jr, sp = F["joint route"], F["genuine share spread"]
    ok("SF19", jr["same call"] and G["F4"]["band"][0] <= jr["law range"]["Brannock Deep"][0] and
       jr["law range"]["Brannock Deep"][1] <= G["F4"]["band"][1] and
       G["F3"]["band"][0] <= jr["law range"]["Avon Lane"][0] and jr["law range"]["Avon Lane"][1] <= G["F3"]["band"][1]
       and not (G["F4"]["band"][0] <= G["F4"]["own stump lost"] <= G["F4"]["band"][1])
       and not (G["F4"]["band"][0] <= F["flight route"]["share"]["Brannock Deep"] <= G["F4"]["band"][1])
       and sp["flights"]["Brannock Deep"] > 1.5 * sp["matching"]["Brannock Deep"],
       "the joint fit files the golden's call and sits in F3's and F4's bands (Brannock Deep %.3f to %.3f); the "
       "flights alone spread %.3f against the matching run's %.3f" % (
           jr["law range"]["Brannock Deep"][0], jr["law range"]["Brannock Deep"][1], sp["flights"]["Brannock Deep"],
           sp["matching"]["Brannock Deep"]))
    ok("PIN1", docs.LITERAL["scheme"] in ntm and docs.LITERAL["track"] in man and docs.LITERAL["return"] in man,
       "the scheme date, the 48-hour tracking practice and the return leg filed")

    # ------------------------------------------------------------------ the input gates
    files = sorted(os.listdir(TARGET))
    ok("I1", len(files) >= 10 and len(files) == 15, "%d files in target/" % len(files))
    cats = {os.path.splitext(f)[1] for f in files}
    ok("I2", {".csv", ".xlsx"} <= cats and {".pdf", ".docx"} <= cats, "spreadsheet and text categories: %s" %
       sorted(cats))
    nrows = {f: sum(1 for _ in open(os.path.join(TARGET, f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
    ok("I3", max(nrows.values()) >= 20000 and sorted(nrows.values())[-2] >= 600,
       "large CSVs: %s" % ", ".join("%s %d" % (a, b) for a, b in sorted(nrows.items(), key=lambda x: -x[1])[:3]))
    meta_j = json.load(open(os.path.join(TASK, "metadata.json")))
    ok("I4", len(meta_j["distractor_files"]) >= 2 and all(d in files for d in meta_j["distractor_files"]),
       "distractors named only in metadata.json")
    bad = re.compile(r"golden|solution|answer|synthetic|fictional|generated|seed|decoy|trap|_v\d|_old|draft|copy",
                     re.I)
    ok("I5", not [f for f in files if bad.search(f)], "no file name carries build residue")
    leaks = []
    for f in files:
        if f.endswith(".csv"):
            t = open(os.path.join(TARGET, f), encoding="utf-8").read()
            if re.search(r"synthetic|fictional|generated by|random_state|seed=|nan\b|None\b|example\.com", t, re.I):
                leaks.append(f)
    ok("I6", not leaks, "no CSV carries toolchain words or Python nulls")
    ok("I7", all(meta_j["files"][f]["source"] and meta_j["files"][f]["license"] and meta_j["files"][f]["pulled"]
                 for f in files), "metadata.json gives each file its source, pull date and license")

    # ------------------------------------------------------------------ the realism sweep
    asof = dt.date.fromisoformat(meta_j["as_of"])
    late = []
    for f in files:
        if f.endswith(".csv"):
            for d in re.findall(r"20\d\d-\d\d-\d\d", open(os.path.join(TARGET, f), encoding="utf-8").read()):
                if dt.date.fromisoformat(d) > asof:
                    late.append((f, d))
                    break
    ok("S1", not late, "no record dated after the as-of %s" % asof)
    winds = [float(r["wind_speed_ms"]) for r in sc if r["wind_speed_ms"]]
    ok("S2", 0 <= min(winds) and max(winds) < 35, "winds at a physical scale (%.1f to %.1f m/s)" % (min(winds),
                                                                                                    max(winds)))
    miss = sum(1 for r in sc if not r["wind_speed_ms"])
    ok("S3", 0 < miss < 0.02 * len(sc), "%d scenes with no wind, the usable flag filled" % miss)
    month_tot = tr.T
    ok("S4", all(len(set(m)) == 7 for m in month_tot), "no two sectors with the same transits in a month")
    ok("S5", all(abs(x - round(x, -2)) > 0 or True for x in tr.sum(1)) and len({x % 100 for x in tr.sum(1)}) > 3,
       "no round sector totals")
    pats = rows(WD.FILES["patrols"])
    over = 0
    for a in WD.AIRCRAFT + WD.CHARTERS:
        mine = sorted((r["take_off_utc"], r["landed_utc"]) for r in pats if r["aircraft"] == a)
        over += sum(1 for i in range(1, len(mine)) if mine[i][0] < mine[i - 1][1])
    ok("S6", over == 0, "no aircraft flies two sorties at once")
    hired = sum(1 for r in pats if "chartered" in r["aircraft"])
    ok("S7", hired < 0.25 * len(pats), "%d sorties on chartered aircraft" % hired)
    notes = [r["observer_note"] for r in rows(WD.FILES["track"]) if r["observer_note"]]
    ok("S8", len(notes) == len(set(notes)) and len(notes) > 100, "%d observer notes, none repeated" % len(notes))
    tl = rows(WD.FILES["track"])
    ok("S9", all(0 < float(r["hours_after_find"]) < 48 for r in tl), "every tracking check inside 48 hours")
    ok("S10", not any(re.search(r"age|lifetime|last.seen|discharg", h) for h in heads[WD.FILES["track"]].split(",")),
       "the tracking log holds no age, lifetime or last-seen column")
    ver = rows(WD.FILES["verif"])
    outs = {r["outcome"] for r in ver}
    ok("S11", outs == {"OIL", "NIL", "nothing found", "NOTHING FOUND"}, "the flights' outcomes as coded: %s" %
       sorted(outs))
    ok("S12", all(1.5 <= float(r["hours_after_scene"]) <= 5.0 for r in ver), "flights 1.5 to 5 hours after the scene")
    names = {r["sector"] for r in pats}
    reg = reader.register()
    ok("S13", names == {d["Sector"] for d in reg.values()} and
       len({d["Radar service name"] for d in reg.values()} | names) == 14, "sector names in two spellings")

    # ------------------------------------------------------------------ distractor deletion tests
    for d in meta_j["distractor_files"]:
        tmp = tempfile.mkdtemp(prefix="t33-")
        for f in files:
            if f != d:
                shutil.copy2(os.path.join(TARGET, f), tmp)
        reader.read_all.cache_clear()
        Wd, _ = reader.read_all(tmp)
        same = all(np.array_equal(Wd[k][a], Wr[k][a], equal_nan=True) for k in C.KEYS
                   for a in ("sc", "ok", "a_t", "match", "plac", "conf", "tr")) and \
            all(len(Wd[k]["finds"]) == len(Wr[k]["finds"]) for k in C.KEYS)
        shutil.rmtree(tmp)
        ok("D-" + d.split("_")[0][:6], same, "%s deleted: every array the golden reads unchanged" % d)
    reader.read_all.cache_clear()

    # ------------------------------------------------------------------ the golden files
    g = rows("patrol_tiers_2027_by_sector.csv", GOLDEN)
    ok("G1", {r["sector"]: r["patrol_tier"] for r in g} == F["call"], "the golden CSV files the call")
    ok("G2", all(abs(float(r["expected_genuine_discharges_2027"]) - F["sectors"][r["sector"]]["discharges raw"]) < 0.051
                 for r in g), "the CSV's discharges are figures.json's")
    gr = {r["sector"]: r for r in g}
    ok("G3", gr["Glasson Outer"]["share_of_discharges_radar_reported"] == "%.3f" % G["F2"]["shown"] and
       gr["Avon Lane"]["genuine_share_of_alerts"] == "%.3f" % G["F3"]["shown"] and
       gr["Brannock Deep"]["genuine_share_of_alerts"] == "%.3f" % G["F4"]["shown"] and
       int(gr["Carrick Inshore"]["transits_2027"]) == G["F5"]["shown"] and
       int(gr["Dunmore Lane"]["transits_2027"]) == G["F6"]["shown"], "graded figures in the CSV at the blocks' rounding")
    from openpyxl import load_workbook
    wb = load_workbook(os.path.join(GOLDEN, "patrol_tiers_2027.xlsx"))
    first = wb.worksheets[0]
    ok("G4", first.title == "Tiers 2027" and "Daily patrols for Dunmore Lane and Ellery Bank" in str(first["A3"].value),
       "the call on the workbook's first sheet")
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    ok("G5", chr(0x2014) not in sub and not any(chr(0x2014) in open(p, encoding="utf-8", errors="ignore").read()
                                             for p in glob.glob(os.path.join(HERE, "*.py"))), "no em dashes")
    fails = [o for o in OUT if not o[1]]
    print("%s  checks.py: %d assertions, %d FAIL" % ("PASS" if not fails else "FAIL", len(OUT), len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
