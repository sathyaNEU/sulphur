#!/usr/bin/env python3
"""checks.py: the build's assertions on the cut pack: core.py on the pack (CORE PASS level 5, figures.json and
effort.json as the pack gives them now), the call, every graded figure in its band with every shortcut and run route
outside it, the forks the judge raised (step 1's other clocks, step 2's other estimates, step 3's today's-level
routes), the thinnest margin, every fork-table row SF1 to SF28, the judge's stage 4 fixes, the input gates, the never-filed sweep, the
confidence class as texture and the golden files.

    python3 task33/generator/checks.py
"""
import csv
import json
import os
import re
import subprocess
import sys
import zipfile

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import docs  # noqa: E402
import results  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
OUT = []
CALL = {"Avon Lane": "daily", "Brannock Deep": "weekly", "Carrick Inshore": "radar only", "Dunmore Lane": "weekly",
        "Ellery Bank": "daily", "Fenwick Shoal": "radar only", "Glasson Outer": "daily"}
PIN = "Where the record supports more than one estimate, take the one that uses every part of it that bears on the figure."
NEVER = ["discharge clock", "discharge hour", "night discharge", "catch by hour", "inverse weight", "horvitz",
         "residual life", "length bias", "length-bias", "equilibrium", "tasking rule", "tasking rate", "naming rate",
         "chance rate", "placebo", "dark ship", "adoption", "s-curve", "logistic", "still moving", "conserved",
         "genuine share", "at any hour", "at night"]


def ok(label, cond, msg=""):
    OUT.append((label, bool(cond), msg))
    print("%s  %-6s %s" % ("PASS" if cond else "FAIL", label, msg))


def pdf_text(name):
    return re.sub(r"\s+", " ", subprocess.run(["pdftotext", os.path.join(TARGET, name), "-"], capture_output=True,
                                              text=True).stdout)


def docx_text(name):
    with zipfile.ZipFile(os.path.join(TARGET, name)) as z:
        x = z.read("word/document.xml").decode()
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", " \n", x)))


def rows(name, folder=TARGET):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sq(s):
    return re.sub(r"[\s\-]", "", s)


def has(lit, text):
    return sq(lit) in sq(text)


def inside(v, band):
    return band[0] <= v <= band[1]


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    E = json.load(open(os.path.join(HERE, "effort.json")))
    F2, E2, spec, B, printout = results.compute()
    G = F["figures"]
    figs = {f["id"]: f for f in spec["figures"]}

    # ------------------------------------------------------------------ core on the pack
    ok("K1", printout.strip().splitlines()[-1] == "CORE PASS level 5  task33", "core.py on the pack: CORE PASS level 5")
    ok("K2", not [l for l in printout.splitlines() if l.startswith("FAIL")], "no corelib row fails on the pack")
    ok("K3", json.dumps(F2, sort_keys=True, default=float) == json.dumps(F, sort_keys=True, default=float),
       "figures.json is what the pack gives now")
    ok("K4", json.dumps(E2, sort_keys=True, default=float) == json.dumps(E, sort_keys=True, default=float),
       "effort.json is what the pack gives now")
    ok("K5", F["call"] == CALL, "the call: %s" % F["call"])

    # ------------------------------------------------------------------ graded figures and routes
    for fid, f in figs.items():
        own = {"R1": "S1", "R2": "S2", "R3": "S3"}[f["step"]]
        ok("B" + fid[1], inside(f["golden"], f["band"]) and all(inside(v, f["band"]) for v in f["family"]),
           "%s golden %.4g in its band %.4g to %.4g with its rebuilds" % (fid, f["golden"], *f["band"]))
        ok("H" + fid[1], not inside(f["lattice"][own], f["band"]),
           "%s its own shortcut %.4g lands outside the band" % (fid, f["lattice"][own]))
        hit = [k for k, v in f["routes"].items() if inside(v, f["band"]) and not (k == "generous" and f["step"] == "R3")]
        ok("Q" + fid[1], not hit, "%s no run route lands the band%s" % (fid, (": " + ", ".join(hit)) if hit else ""))
    # the generous route earns step 3 by design (its ramp keeps half of it, core's one-fact row)
    # ------------------------------------------------------------------ the judge's forks
    for lab, v in F["step1 routes"].items():
        ok("J1", not (v["inside F1 band"] and v["inside F2 band"]), "step 1, %s: F1 %.4f F2 %.4f, %s" % (
            lab, v["F1"], v["F2"], "same call" if v["same call"] else "other call"))
    for lab, v in F["step3 routes"].items():
        ok("J3", not (v["inside F5 band"] and v["inside F6 band"]), "step 3, %s: F5 %d F6 %d, %s" % (
            lab, v["F5"], v["F6"], "same call" if v["same call"] else "other call"))
    r2 = {v["key"]: v for v in F["step2 routes"].values()}
    for key in ("hurried", "rigorous", "flights", "over", "strat_cond", "strat_cond_090", "strat_eq_090", "strat_eq_1",
                "strat_raw", "tasking", "pooled"):
        v = r2[key]
        ok("J2", not (v["inside F3 band"] or v["inside F4 band"]), "step 2, %s: F3 %.4f F4 %.4f outside, %s" % (
            key, v["F3"], v["F4"], "same call" if v["same call"] else "other call"))
    for key in ("eq_fit", "eq_090"):
        v = r2[key]
        ok("J2", v["inside F3 band"] and v["inside F4 band"] and v["same call"],
           "step 2, %s (SF9's admitted variant): inside both bands, same call" % key)
    m = F["margins by step"]["Dunmore Lane"]
    ok("M1", m["margin over twice the largest"] >= 1.0, "Dunmore Lane's margin %.1f against twice its largest step "
       "spread %.2f" % (m["margin"], 2 * max(m["step spreads"])))
    ok("M2", all(v["margin over twice the largest"] >= 1.0 for v in F["margins by step"].values()),
       "every sector clear of its line by twice its largest step spread")
    ok("M3", F["battery"]["calls agreeing"] == F["battery"]["variants"] >= 12, "the twelve rebuilds file one call")

    # ------------------------------------------------------------------ the fork table
    pol, hb, man, ntm = docx_text(WD.FILES["policy"]), pdf_text(WD.FILES["handbook"]), pdf_text(WD.FILES["manual"]), \
        pdf_text(WD.FILES["notice"])
    prompt = open(os.path.join(TASK, "prompt.txt")).read()
    L = docs.LITERAL
    ok("SF1", L["count"] in pol and C.L_MIN == 1.0 and "for an hour or more" in prompt, "the counted discharge")
    ok("SF2", L["year"] in pol and "2027" in prompt, "the calendar year 2027")
    ok("SF3", L["tiers"] in pol and results.tier(75.0) == 1 and results.tier(150.0) == 1 and results.tier(150.01) == 2,
       "the tier lines, 75 and 150 weekly")
    ok("SF4", L["transits"] in pol, "a transit is a ship's passage either direction as the AIS counts it")
    ok("SF5", L["basis"] in pol, "policy 3.5 verbatim")
    ok("SF6", "from 2021 to 2026" in prompt, "the window 2021 to 2026")
    ok("SF7", has(L["window"], hb) and has(L["pdet"], hb) and C.P_DET == 0.85 and tuple(C.WIN) == (2.5, 11.0),
       "the wind window and report chance filed")
    ok("SF8", has(L["sight"], man) and C.P_SEE == 0.90, "the sighting rate filed")
    ok("SF9", len(B["V1"]) >= 5 and all(r2[k]["same call"] for k in ("eq_fit", "eq_090")),
       "admitted lifetime forms and the equilibrium life keep the call")
    ok("SF10", any(v.endswith("_2") for v in B["V1"]) and any(v.endswith("_3") for v in B["V1"]), "clock bins 1 to 3 h")
    ok("SF11", any("half" in v for v in B["V2"]) and any("age" in v for v in B["V2"]), "halves and age bins in V2")
    ok("SF12", r2["tasking"]["same call"] and r2["pooled"]["same call"], "the tasking-weighted routes keep the tiers")
    ok("SF13", 0.49 <= F["step2"]["naming rate"] <= 0.51, "one naming rate for the record: %.3f" % F["step2"]["naming rate"])
    ok("SF14", len(B["V3"]) == 5, "the split on three paths and two season forms")
    ok("SF15", PIN in prompt and "most tightly" not in prompt, "the prompt's pin: every part of the record")
    ok("SF16", F["dedup"] > 0 and F["offset rows"] > 0, "duplicate deliveries %d, local-time rows %d" % (
        F["dedup"], F["offset rows"]))
    ok("SF17", L["genuine"] in pol, "a genuine discharge counts named or not, confirmed or not")
    outs = {r["outcome"] for r in rows(WD.FILES["verif"])}
    ok("SF18", outs == {"OIL", "NIL", "nothing found", "NOTHING FOUND"}, "flight outcomes: %s" % sorted(outs))
    shifts = {int(r["date_shift_days"]) for r in rows(WD.FILES["runs"])}
    ok("SF19", shifts == set(range(-10, 11)), "shift 0 and the twenty shifted dates")
    ok("SF20", all(not (v["inside F1 band"] or v["inside F2 band"]) for v in F["step1 routes"].values()),
       "step 1's other clocks all outside F1's and F2's bands")
    ok("SF21", all(not (v["inside F5 band"] or v["inside F6 band"]) for v in F["step3 routes"].values()),
       "step 3's today's-level routes all outside F5's and F6's bands")
    ok("SF22", has(L["scheme"], ntm) and has("DML-NI", ntm), "the scheme date and the lane code filed")

    # ------------------------------------------------------------------ stage 4: the judge's fixes
    ok("SF23", L["tight"] == ("Where the record supports more than one estimate of a figure, the contractor reports "
                              "the one that uses every part of the record that bears on that figure.")
       and has(L["tight"], pol), "policy 3.7 states the prompt's selection rule")
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    texts = {"prompt.txt": prompt, "submission.md": sub, WD.FILES["policy"]: pol, WD.FILES["handbook"]: hb,
             WD.FILES["manual"]: man, WD.FILES["notice"]: ntm}
    for folder in (TARGET, GOLDEN):
        for n in sorted(os.listdir(folder)):
            fp = os.path.join(folder, n)
            if n.endswith(".csv"):
                texts[n] = open(fp, encoding="utf-8").read()
            elif n.endswith(".xlsx"):
                wbx = load_workbook(fp, read_only=True)
                texts[n] = " ".join(str(c) for ws in wbx for r in ws.iter_rows(values_only=True) for c in r if c)
    tight = [n for n, t in texts.items() if "most tightly" in sq(t).lower() or "most tightly" in t.lower()
             or "mosttightly" in sq(t).lower()]
    ok("SF24", not tight and len(texts) >= 17, "'most tightly' in no shipped file, golden or block (%d read)%s" % (
        len(texts), (": " + ", ".join(tight)) if tight else ""))
    jf = F["judge forks"]
    for form, v in jf["lifetime laws"].items():
        ok("W1", v["inside F1 band"] and v["inside F2 band"] and v["same call"],
           "the %s law: F1 %.4f F2 %.4f inside the widened bands, same call" % (form, v["F1"], v["F2"]))
    for lab, v in F["step1 routes"].items():
        ok("W2", not (v["inside F1 band"] or v["inside F2 band"]), "shortcut outside both widened bands: %s %.4f %.4f"
           % (lab, v["F1"], v["F2"]))
    cb = jf["clock bins"]
    for wd in ("4 h", "6 h"):
        ok("W2", not (cb[wd]["inside F1 band"] or cb[wd]["inside F2 band"]),
           "clock on %s bins outside both widened bands: %.4f %.4f" % (wd, cb[wd]["F1"], cb[wd]["F2"]))
    ok("W3", all(cb[wd]["inside F1 band"] and cb[wd]["inside F2 band"] and cb[wd]["same call"]
                 for wd in ("1 h", "2 h", "3 h")) and abs(cb["no bins"]["F1"] - G["F1"]["golden"]) < 0.002,
       "1 to 3 h bins and the unbinned clock agree with the golden")
    ok("SF25", abs(cb["4 h"]["predicted age h"] - F["falsification"]["observed"]) > 1.0 and cb["6 h"]["same call"]
       and cb["Brannock Deep catch 12 to 18 h"][1] > 1.5 * cb["Brannock Deep catch 12 to 18 h"][0],
       "4 h bins fail the age check (%.2f h); 6 h bins pool a catch from %.3f to %.3f" % (
           cb["4 h"]["predicted age h"], *cb["Brannock Deep catch 12 to 18 h"]))
    pc = jf["clock per sector"]
    ok("SF26", pc["moved"] == {"Dunmore Lane": "radar only"} and pc["sectors"]["Dunmore Lane"]["own names"] < 25
       and PIN in prompt, "one clock per sector moves Dunmore Lane (%.1f) on %.1f own names; the prompt's rule pools" %
       (pc["totals"]["Dunmore Lane"], pc["sectors"]["Dunmore Lane"]["own names"]))
    ps = jf["naming rate per sector"]
    ok("SF27", ps["moved"] == {"Dunmore Lane": "radar only"} and ps["rates"]["Dunmore Lane"] >= 0.999
       and ps["p"] > 0.05 and ps["pooled shares agree"] and PIN in prompt,
       "one naming rate per sector: Dunmore Lane at %.3f on %d flights; LR %.2f on %d df, p %.2f" % (
           ps["rates"]["Dunmore Lane"], ps["Dunmore Lane flights"], ps["likelihood ratio"], ps["df"], ps["p"]))
    lm = "the offshore share in the record's last month carried through 2027"
    ok("SF28", lm in F["step3 routes"] and not (F["step3 routes"][lm]["inside F5 band"]
                                                or F["step3 routes"][lm]["inside F6 band"])
       and F["step3"]["offshore share by month"][-1][1] > F["step3"]["offshore share by month"][-2][1],
       "the share held at December 2026 outside both bands; the share still rising in the last month")
    ar = jf["admitted range"]
    keep = all(results.tier(lo) == results.tier(hi) == results.tier(F["sectors"][n]["discharges raw"])
               for n, (lo, hi) in ar["by sector"].items())
    ok("M4", keep and ar["combinations"] >= 500, "every admitted form crossed (%d) keeps every tier; Dunmore Lane "
       "%.1f to %.1f" % (ar["combinations"], *ar["by sector"]["Dunmore Lane"]))
    ok("C1", "bootstrap" not in sub.lower() and "sd " not in sub, "no bootstrap sd in the answer blocks")
    sect_lines = [l for l in sub.split("## Step-by-Step")[0].splitlines() if re.match(r"\s+[a-g]\. ", l)]
    ok("C2", len(sect_lines) == 21, "every sector under each of the three asks (%d lines)" % len(sect_lines))
    ok("C3", has("averaged over the age law", sub) and has("at the mean age of", sub), "step 2's survival wording")

    # ------------------------------------------------------------------ input gates and the never-filed sweep
    names = sorted(os.listdir(TARGET))
    ok("G1", len(names) == 15 and set(WD.FILES.values()) == set(names), "15 files: twelve real, three distractors")
    nrun = len(rows(WD.FILES["runs"]))
    ok("G2", nrun >= 20000, "ais_matching_runs.csv %d rows" % nrun)
    big = [n for n in names if n.endswith(".csv") and n != WD.FILES["runs"] and n not in WD.DISTRACTORS
           and len(rows(n)) >= 600]
    ok("G3", len(big) >= 1, "a second large messy CSV: %s" % ", ".join(big))
    meta = json.load(open(os.path.join(TASK, "metadata.json")))
    ok("G4", all(meta["files"][n]["source"] and meta["files"][n]["license"] and meta["files"][n]["pulled"]
                 for n in names), "source, pull date and licence for every file in metadata.json")
    blob = [pol.lower(), hb.lower(), man.lower(), ntm.lower()]
    for n in names:
        if n.endswith(".csv"):
            with open(os.path.join(TARGET, n), encoding="utf-8") as f:
                blob.append(f.read().lower())
    wb = load_workbook(os.path.join(TARGET, WD.FILES["register"]), read_only=True)
    blob.append(" ".join(str(c) for ws in wb for r in ws.iter_rows(values_only=True) for c in r if c).lower())
    hits = [t for t in NEVER if any(t in b for b in blob)]
    ok("N1", not hits, "never-filed terms absent from the pack%s" % ((": " + ", ".join(hits)) if hits else ""))
    ok("N2", F["class A share"]["outside"], "class A shares %s outside the step 2 bands" %
       F["class A share"]["by sector"])
    hdr = {n: list(rows(n)[0].keys()) for n in WD.DISTRACTORS}
    bad = [h for hs in hdr.values() for h in hs if re.search(r"rate|share|catch|forecast|named|genuine", h)]
    ok("N3", not bad, "distractor columns carry no rate, share or forecast")

    # ------------------------------------------------------------------ the golden files
    g = rows("patrol_tiers_2027_by_sector.csv", GOLDEN)
    good = all(abs(float(r["expected_genuine_discharges_2027"]) - F["sectors"][r["sector"]]["discharges 2027"]) < 1e-9
               and r["patrol_tier_2027"] == F["call"][r["sector"]] for r in g)
    ok("D1", len(g) == 7 and good, "the CSV's seven rows carry the call and the discharges")
    rr = {r["sector"]: r for r in g}
    ok("D2", abs(float(rr["Brannock Deep"]["share_of_genuine_discharges_radar_reported_2021_2026"]) - G["F1"]["golden"])
       < 1e-4 and abs(float(rr["Avon Lane"]["share_of_alerts_genuine_2021_2026"]) - G["F3"]["golden"]) < 1e-4 and
       int(rr["Carrick Inshore"]["transits_2027"]) == G["F5"]["shown"], "the CSV's graded cells equal figures.json")
    wbg = load_workbook(os.path.join(GOLDEN, "patrol_tiers_2027.xlsx"), read_only=True)
    first = wbg.worksheets[0]
    cells = [str(c) for r in first.iter_rows(values_only=True) for c in r if c]
    ok("D3", wbg.sheetnames[0] == "Tiers 2027" and any(c.startswith("Daily patrols over") for c in cells),
       "the workbook's first sheet carries the call")
    ok("D4", sorted(os.listdir(GOLDEN)) == ["patrol_tiers_2027.xlsx", "patrol_tiers_2027_by_sector.csv"],
       "the golden holds exactly the two requested files")

    fails = [o for o in OUT if not o[1]]
    print("%s  checks.py: %d assertions, %d FAIL" % ("PASS" if not fails else "FAIL", len(OUT), len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
