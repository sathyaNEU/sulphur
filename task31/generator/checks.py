"""The generator's assertions on the cut pack (dataset-generation section 11): the input gates, the Build brief's
Process checks (a) to (e) in all four valleys, every row of the semantic fork table (SF1 to SF18), the box excess
under the two-check admission rule (the whole partition, the shift-predictor rival in its six forms, the two refusal
figures against their floors), the bar block (R1 to R7 and the rubric lines), the mess reversed to core.py's arrays and
the golden recomputed from the pack against core.py's own, the goldens against figures.json, and the realism sweep.
Exit 1 on any FAIL.

    python3 task31/generator/checks.py
"""
import contextlib
import io
import json
import os
import re
import sys
import zipfile

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import reader  # noqa: E402
import render  # noqa: E402
import results  # noqa: E402
import sheets  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
META = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
FN = render.FILES
V = core.VALLEYS
FAILS = []
COUNT = [0]
BANNED = ("turnover", "churn", "variance", "squared", "pair count", "correlogram", "cross-correlation",
          "cross correlation")


def check(label, cond, detail=""):
    COUNT[0] += 1
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        FAILS.append(label)


def path(name):
    return os.path.join(TARGET, name)


def pdf_text(name):
    from pypdf import PdfReader
    return re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in PdfReader(path(name)).pages))


def main():
    files = sorted(f for f in os.listdir(TARGET) if not f.startswith("."))

    # ------------------------------------------------------------------------------------------- input gates
    check("G1 ten or more usable files", len(files) >= 10, len(files))
    cat = {"csv": "spreadsheet", "xlsx": "spreadsheet", "pdf": "text", "png": "image"}
    cats = {cat.get(f.rsplit(".", 1)[-1]) for f in files} - {None}
    check("G2 two or more file categories", len(cats) >= 2, sorted(cats))
    nrows = {f: sum(1 for _ in open(path(f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
    check("G3 a CSV of 20,000 rows or more (the controller export)", nrows[FN["bays"]] >= 20000, nrows[FN["bays"]])
    second = [f for f in nrows if f != FN["bays"] and nrows[f] >= 500]
    check("G3 a second large CSV of 10 to 20 printed pages or more", len(second) >= 1, second[:3])
    road = {render.site_file(s): nrows[render.site_file(s)] for v in V for s in render.SITES[v]}
    tot = sum(road.values())
    check("G3 road logs about 3.0 million rows, 216,000 to 533,000 a station",
          2.9e6 <= tot <= 3.1e6 and all(216000 <= n <= 533000 for n in road.values()), (tot, min(road.values()),
                                                                                       max(road.values())))
    dis = META.get("distractor_files") or []
    check("G4 two or more distractors, unlabelled", len(dis) >= 2 and all(f in files for f in dis) and not any(
        re.search(r"distract|decoy|unused|noise", f, re.I) for f in files), dis)
    check("G5 metadata.json outside target/", not os.path.exists(path("metadata.json")) and
          os.path.exists(os.path.join(TASK, "metadata.json")))
    check("G5 no data dictionary, readme, field notes or manifest",
          not any(re.search(r"readme|dictionary|manifest|field_notes|schema|codebook", f, re.I) for f in files))
    check("G5 every file in metadata.json", set(META["files"]) == set(files), sorted(set(files) ^ set(META["files"])))

    # ------------------------------------------------------------------------------------------- never filed
    heads = {f: open(path(f), encoding="utf-8").readline().strip().lower() for f in files if f.endswith(".csv")}
    check("NF the controller export carries no free, event, visit or turnover column",
          heads[FN["bays"]] == "controller_id,site_label,timestamp,occupied", heads[FN["bays"]])
    check("NF the road logs carry a site, a time and a direction only",
          all(heads[f] == "site,date_time,dir" for f in road), {heads[f] for f in road})
    bad_cols = [f for f, h in heads.items() if re.search(r"arriv|visit|turnover|churn|dwell|stay|plate|class|speed|"
                                                          r"through|origin|occupancy_rate", h)]
    check("NF no arrival, visit, stay, plate, class, speed or through column in any CSV", not bad_cols, bad_cols)
    texts = {f: pdf_text(f) for f in files if f.endswith(".pdf")}
    low = {f: t.lower() for f, t in texts.items()}
    check("NF no document uses the stump vocabulary", not any(b in t for t in low.values() for b in BANNED),
          [(f, b) for f, t in low.items() for b in BANNED if b in t])
    check("NF no document says the logs can be paired, matched, lagged or correlated",
          not any(re.search(r"\b(pair(ed|ing)?|match(ed|ing)?|lag(ged)?|correlat\w*)\b", t) for t in low.values()),
          [f for f, t in low.items() if re.search(r"\b(pair(ed|ing)?|match(ed|ing)?|lag(ged)?|correlat\w*)\b", t)])
    check("NF no document states a through share, journey time or undercount",
          not any(re.search(r"through traffic|journey time|undercount|fall short|offset", t) for t in low.values()))
    check("NF no file name names a stump", not any(re.search(r"through|turnover|pair|lag|movement|offset", f, re.I)
                                                   for f in files))

    # ------------------------------------------------------------------------------------------- the world read back
    W = core.build_world()
    Wp, P = reader.world(TARGET, W)
    same_occ = all(np.array_equal(a["occ"], b["occ"]) for v in V for a, b in zip(W[v]["parks"], Wp[v]["parks"]))
    check("MESS the controller export read back equals core.py's occupancy, every car park, day and mark", same_occ)
    same_road = all(np.array_equal(np.floor(e1[k]), e2[k]) for v in V
                    for (e1, _), (e2, _) in zip(W[v]["road"], Wp[v]["road"]) for k in e1)
    check("MESS the road logs read back equal core.py's passages floored to the second, every station and day",
          same_road)
    dup_rows = {s_: int(pd.read_csv(path(render.site_file(s_)), dtype=str).duplicated().sum())
                for v in V for s_ in render.SITES[v]}
    check("SF19 no road-log row repeats (no two passages in one direction at a site share a second), so dropping "
          "duplicate rows changes nothing", sum(dup_rows.values()) == 0, dup_rows)
    lane_same = sum(int((np.diff(np.sort(ev[k])) == 0).sum()) for v in V for ev, _ in Wp[v]["road"] for k in ev)
    check("SF19 no lane carries two passages in one second in the read-back", lane_same == 0, lane_same)
    bs = P["bay_stats"]
    check("MESS re-sent marks carry the same value as the first", bs["repeat_values_agree"] and bs["repeats"] > 0,
          bs["repeats"])
    check("MESS late stretches present and put back in order", bs["out_of_order"] > 0, bs["out_of_order"])
    check("MESS overnight rows present, some held by a stuck bay, cleared at 05:00",
          bs["overnight_rows"] > 0 and bs["overnight_nonzero"] > 0 and bs["nonzero_at_0500"] == 0,
          (bs["overnight_rows"], bs["overnight_nonzero"]))
    raw = pd.read_csv(path(FN["bays"]), dtype=str)
    check("MESS two timestamp formats", raw["timestamp"].str.match(r"^\d{4}-").any() and
          raw["timestamp"].str.match(r"^\d{2}-[A-Z][a-z]{2}-").any())
    reg = pd.read_csv(path(FN["register"]), dtype=str, keep_default_na=False)
    labels = set(raw["site_label"]) - set(reg["name"])
    check("MESS controller labels differ from register names, the controller id resolves every row",
          labels == set(raw["site_label"]) and set(raw["controller_id"]) <= set(reg["controller"]))
    s06 = pd.read_csv(path(render.site_file(render.UTC_SITE)), dtype=str)
    check("SF18 site 06 on UTC: its first passages an hour before the day opens",
          (s06["date_time"].str.slice(11, 13).astype(int) < 5).any())
    codes = {s: set(pd.read_csv(path(render.site_file(s)), dtype=str, usecols=["dir"])["dir"])
             for v in V for s in render.SITES[v]}
    check("SF18 compass codes at sites 02 and 07, signs elsewhere",
          all(codes[s] == ({"E", "W"} if s in render.COMPASS else {"+", "-"}) for s in codes), codes)

    # ------------------------------------------------------------------------------------------- the golden from the pack
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        spec_core = core.main(False)
        fam_core = list(core.FAMILY_FAILS)
    R = results.on_pack(TARGET, box=True)
    spec = R["spec"]
    check("CORE core.py on the cut pack: CORE PASS, the window-match family clean",
          R["rc"] == 0 and not R["family_fails"] and "CORE PASS level 4" in R["grade"], R["grade"].strip().splitlines()[-1])
    check("CORE on the cut pack no member band reaches a module line, the call holds under the full cross of the "
          "rebuilds, and no lane holds two passages in one second", not R["band_fails"], R["band_fails"])
    check("CORE core.py on its own world passes the family too", not fam_core)
    for m in core.MEMBERS:
        a, b = spec["members"][m]["golden"], spec_core["members"][m]["golden"]
        check("GOLD %s's load from the pack equals core.py's to the last digit" % m, a == b, (a, b))
    fc = {f["id"]: f for f in spec_core["figures"]}
    for f in spec["figures"]:
        if "golden" in f:
            check("GOLD %s from the pack equals core.py's" % f["id"], f["golden"] == fc[f["id"]]["golden"],
                  (f["golden"], fc[f["id"]]["golden"]))
        check("BAND %s's band from the pack equals core.py's" % f["id"], f["band"] == fc[f["id"]]["band"])
    check("GOLD figures.json is this run", F["members"] == {m: spec["members"][m]["golden"] for m in core.MEMBERS})

    # ------------------------------------------------------------------------------------------- process checks
    pr = F["process"]
    hours = {"Corvendale": 10, "Thrangill": 17, "Wythebeck": 16, "Stanraw": 17}
    check("(a) the main stream's daily through vehicles follow the visiting days, 0.7 or more in every valley",
          all(pr[v]["a_core"] >= 0.7 for v in V), {v: round(pr[v]["a_core"], 3) for v in V})
    check("(a) in the shipped files the main gateway's daily entries follow the summed rises, 0.8 or more",
          all(pr[v]["a_pack"] >= 0.8 for v in V), {v: round(pr[v]["a_pack"], 3) for v in V})
    check("(b) four streams in every valley, two touring and two working-week",
          all(pr[v]["streams"] == 4 and pr[v]["kinds"] == ["tour", "tour", "work", "work"] for v in V))
    check("(b) the main direction carries 10 times the reverse or more", all(pr[v]["ratio"] >= 10 for v in V),
          {v: round(pr[v]["ratio"], 1) for v in V})
    check("(b) the main stream enters at the busier gateway",
          all(pr[v]["busier_west"] == (pr[v]["main"] == "WE") for v in V))
    check("(b) the peak entry hour at the main gateway in the shipped logs", all(pr[v]["peak_hour"] == hours[v] for v in V),
          {v: pr[v]["peak_hour"] for v in V})
    check("(c) brief-stop share between 0.4 and 0.65", all(0.4 <= pr[v]["brief"] <= 0.65 for v in V))
    check("(c) half or more of the main gateway's exits before 14:00", all(pr[v]["exits_before_14"] >= 0.5 for v in V),
          {v: round(pr[v]["exits_before_14"], 3) for v in V})
    check("(d) residents 0.8 at the busier end", all(abs(pr[v]["res_busier"] - 0.8) < 1e-9 for v in V))
    fam = E["family"]
    check("(e) the window-match family: 204 routes re-priced on the cut pack, every one a wrong call at 50 or under "
          "on both rubrics", len(fam) == 204 and not any(r["call_right"] or r["house"] > 50 or r["v4"] > 50
                                                         for r in fam),
          "dearest %.1f / %.1f" % (max(r["house"] for r in fam), max(r["v4"] for r in fam)))

    # ------------------------------------------------------------------------------------------- the box excess, two checks
    B = R["box"]
    for typ, g in B["groupings"].items():
        check("BOX %s: 156 admissible settings" % typ, g["settings"] == 156, g["settings"])
        check("BOX %s: one or more admitted, none outside a range or flipping the call" % typ,
              len(g["admitted"]) >= 1 and not g["admitted_outside"], len(g["admitted"]))
        check("BOX %s: every setting outside a range or flipping the call fails a check" % typ,
              not g["unrefused"], "%d outside or flipping, %d unrefused" % (len(g["outside_or_flip"]),
                                                                          len(g["unrefused"])))
        check("BOX %s: every flip fails check 1" % typ, len(g["flips"]) >= 1 and not g["flips_pass_check1"],
              len(g["flips"]))
    n_rival = 0
    for (typ, form), res in B["rival"].items():
        bad = [r for r in res if abs(r["z1"]) < 2 and (r["outside"] or r["flip"])]
        n_rival += sum(1 for r in res if abs(r["z1"]) < 2)
        check("BOX the shift-predictor rival, %s, %s: inside every range wherever its box passes check 1" % (typ, form),
              not bad, [(r["B"], r["hw"]) for r in bad])
    rc2 = F["box"]["rival_c2"]
    check("BOX the rival's C2 range, as the blocks print it, is inside C2's band",
          [round(x, 1) for x in rc2] == F["box"]["rival_c2_print"] and F["split_band"]["Thrangill"][0] <= rc2[0] and
          rc2[1] <= F["split_band"]["Thrangill"][1], [round(x, 2) for x in rc2])
    s6 = B["strip60"]
    check("BOX a box of 60 s on Thrangill's east-to-west road leaves 600 pairs a day or more outside it, z over 2",
          s6["strip_excess"] >= 600 and s6["z"] > 2, "%.0f, z %.1f" % (s6["strip_excess"], s6["z"]))
    for b in (5.0, 10.0):
        x = B["bend"][("Corvendale", 0, b, 0.5)]
        check("BOX flanks half a transit out, box of three deviations, %g s bins: the straight level about 140 pairs a "
              "day under the predictor at Corvendale's transit (133 to 154), z over 2" % b,
              133 <= x["bend"] <= 154 and x["z"] > 2, "%.0f, z %.2f" % (x["bend"], x["z"]))

    # ------------------------------------------------------------------------------------------- the fork table
    g = texts[docs.FILES["guidance"]]
    sf_of = ["SF2", "SF3", "SF4", "SF6", "SF5", "SF7", "SF9", "SF10"]      # docs.FILED["guidance"], in its order
    for sf, sent in zip(sf_of, docs.FILED["guidance"]):
        check("%s filed sentence in the guidance as exported" % sf, sent in g, sent[:60])
    check("SF8 the guidance files the survey as the split's period, each day once",
          "measured over the Trust's road survey of 11 June to 2 September 2026 with each survey day counted once" in g)
    check("SF11 the guidance files the busiest hour as a clock hour of the season's average day, split the same way",
          "the clock hour of the season's average day in which the valley's honeypot car parks take most arrivals, "
          "apportioned to the gateways by the same split" in g)
    se = {"C1_corvendale_arrivals_a_day": (R["T"]["Corvendale"]["se"],
                                           [R["T"]["Corvendale"][k] for k in core.ARR_KEYS]),
          "C2_thrangill_east_split_pct": (100.0 * R["S"]["Thrangill"]["se"],
                                          [100.0 * (1 - R["S"]["Thrangill"][k]) for k in core.SPLIT_KEYS])}
    for fid, (s_, reb) in se.items():
        f_ = next(x for x in spec["figures"] if x["id"] == fid)
        fam = f_["family"] + reb
        want = [min(fam + [f_["golden"] - core.BAND_SE * s_]), max(fam + [f_["golden"] + core.BAND_SE * s_])]
        check("SF14 %s's range runs from the lowest to the highest of its rebuilds and at least 2.5 standard errors "
              "either side of the figure" % fid, np.allclose(f_["band"], want, rtol=0, atol=1e-9), (f_["band"], want))
    check("SF14 no figure's module count moves with the range convention", F["band_margin_to_line"] > 0)
    for name, key in ((docs.FILES["controller"], "controller"), (docs.FILES["survey"], "survey")):
        for sent in docs.FILED[key]:
            check("SF filed sentence in %s" % name, sent in texts[name], sent[:60])
    check("SF1 22 car parks in the scheme, each with a controller in the export",
          (reg["scheme"] == "yes").sum() == 22 and set(reg.loc[reg["scheme"] == "yes", "controller"]) ==
          set(raw["controller_id"]))
    check("SF1 the register's bays at or above each car park's largest count",
          all(int(reg.loc[reg["car_park_code"] == p["code"], "bays"].iloc[0]) >= p["peak"] for v in V for p in F["parks"][v]))
    dates = sorted(set(reader.bay_frame(TARGET)[0]["date"]))
    check("SF3 the export covers the 153 days from 4 May to 3 October 2026",
          len(dates) == 153 and dates[0] == "2026-05-04" and dates[-1] == "2026-10-03")
    occ = P["occ"]
    check("SF4 the count is zero at 05:00 and at 23:00 on every car park and day",
          all((o[:, -1] == 0).all() for o in occ.values()) and bs["nonzero_at_0500"] == 0)
    sdays = sorted(set(pd.read_csv(path(render.site_file("01")), dtype=str, usecols=["date_time"])["date_time"].str.slice(0, 10)))
    check("SF8 the survey's 84 days, 11 June to 2 September 2026",
          len(sdays) == 84 and sdays[0] == "2026-06-11" and sdays[-1] == "2026-09-02")
    check("SF10 modules: one per full 500 on the unrounded load, three at most",
          all(F["modules"][m] == min(int(F["members"][m] // 500), 3) for m in core.MEMBERS))
    check("SF10 no load or range reaches a module line", F["band_margin_to_line"] > 0 and F["margin_to_line"] > 0,
          "%.0f users" % F["band_margin_to_line"])
    gcall = F["answer"]
    fams = [results.answer({m: spec["members"][m]["family"][i] for m in core.MEMBERS}) for i in range(core.NVAR)]
    check("SF12 and SF13 every rebuild files the golden call", all(a == gcall for a in fams))
    c1b = F["arrivals_band"]["Corvendale"]
    check("SF12 C1 inside its band under the six drift removals",
          all(c1b[0] <= x <= c1b[1] for x in F["s1_family"]["Corvendale"]))
    c2b = F["split_band"]["Thrangill"]
    check("SF13 C2 inside its band under the 18 conventions", all(c2b[0] <= x <= c2b[1] for x in F["s2_family"]["Thrangill"]))
    check("SF13 the box excess under the two checks and the predictor rival (above)", n_rival >= 30, n_rival)
    one_lag = {tag: 100 * (1 - R["S"]["Thrangill"][("crude", tag, k)]) for tag in ("one lag, 1.8 transits",
                                                                                   "one lag, 0.5 transits")
               for k in core.CRUDE_BOXES}
    x18 = [R["X"]["Thrangill"]["crude"][("one lag, 1.8 transits", k)][0] for k in core.CRUDE_BOXES]
    x05 = [R["X"]["Thrangill"]["crude"][("one lag, 0.5 transits", k)][0] for k in core.CRUDE_BOXES]
    check("SF13 a level from one lag is not level: Thrangill's minor direction negative at 1.8 transits, far above the "
          "fit at 0.5", max(x18) < 0 and min(x05) > 2 * F["through"]["Thrangill"][0],
          "%.0f to %.0f and %.0f to %.0f against %.0f" % (min(x18), max(x18), min(x05), max(x05),
                                                           F["through"]["Thrangill"][0]))
    hold = {}
    for v in V:
        hrs = set()
        for mode in ("ma3", "d1", "d2", "ma5", "ma7"):
            prof = sum(core.slot_rates(p["occ"], mode)[0] for p in Wp[v]["parks"]).reshape(-1, core.PPH).sum(axis=1)
            hrs.add(5 + int(np.argmax(prof)))
        hold[v] = hrs
    check("SF11 the busiest clock hour the workbook shows holds under every drift removal",
          all(hold[v] == {F["busiest_clock_hour"][v]} for v in V), hold)
    fo = F["falsification_off"]
    check("SF15 the fitted arrivals reproduce Corvendale's rises within 5, every rival off by 20 or more",
          fo["golden"] <= 5 and min(fo["rivals"].values()) >= 20, fo)
    check("SF15 the day's fill sits below the rises it is part of",
          all(F["s1_rivals"]["fill"][v] < F["s1_rivals"]["rises"][v] for v in V))
    ratio = {v: R["X"][v]["dest"] / F["arrivals"][v] for v in V}
    check("SF16 entries that do not pass through per arrival differ by valley (0.74 to 1.39)",
          min(ratio.values()) < 0.8 and max(ratio.values()) > 1.3, {v: round(x, 2) for v, x in ratio.items()})
    check("SF17 raw entries, accumulation, the fit on the car parks' days and the window match all file C2 outside "
          "its band", all(not c2b[0] <= F["s2_rivals"][k]["Thrangill"] <= c2b[1]
                          for k in ("raw", "accum", "regress", "match", "match07", "match12")))
    check("SF17 the window match pairs as many or more at 1.8 transits as at the transit, every road and direction",
          all(F["match_placebo"][v][j] >= F["match"][v][j] for v in V for j in (0, 1)))
    check("SF17 no window match files Thrangill's east split under 73 per cent", F["family"]["c2_range"][0] >= 73.0,
          round(F["family"]["c2_range"][0], 2))
    check("SF17 the cordon reading leaves about one user at Corvendale East",
          F["routes"]["hedge:S1 fitted, S2 by what accumulates at each end"]["Corvendale East"] < 5)

    # ------------------------------------------------------------------------------------------- the bar
    lat = spec["lattice"]
    check("BAR the reflex route misses the call", results.answer(lat["S1+S2"]) != gcall)
    check("BAR S1 lost alone moves the call; S2 lost alone moves the call",
          results.answer(lat["S1"]) != gcall and results.answer(lat["S2"]) != gcall)
    check("BAR the two single drops land on different wrong answers", results.answer(lat["S1"]) != results.answer(lat["S2"]))
    check("BAR C1 falls with S1 alone, C2 with S2 alone",
          not c1b[0] <= F["s1_rivals"]["rises"]["Corvendale"] <= c1b[1] and
          not c2b[0] <= F["s2_rivals"]["raw"]["Thrangill"] <= c2b[1])
    check("BAR every load leaves its band when either stump is lost", all(
        not F["member_band"][m][0] <= lat[k][m] <= F["member_band"][m][1] for m in core.MEMBERS for k in ("S1", "S2")))
    check("BAR the ranges a day-resample gives hold none of the loads", not any(
        F["bootstrap_reflex"][m][0] <= F["members"][m] <= F["bootstrap_reflex"][m][1] for m in core.MEMBERS))
    check("BAR the busiest hour's hurried figures all outside their bands", all(
        not F["busiest_band"][m][0] <= F["busiest_reflex"][m] <= F["busiest_band"][m][1] for m in F["funded"]))
    w = E["weights"]
    asks = [r for r in E["results"] if not re.search("recommend|component", r["graded_as"], re.I)]
    careful = w["instruction"] + sum(w["asks"] / len(asks) for r in asks if r["id"] == "R1")
    check("BAR the careful but hurried pass earns 30 or under", careful <= 30, round(careful, 1))

    # ------------------------------------------------------------------------------------------- distractors and realism
    tk = pd.read_csv(path(FN["tickets"]), dtype=str)
    hrs = tk["duration_bought"].str.split(":", expand=True).astype(int)
    tk["h"] = hrs[0] + hrs[1] / 60.0
    reads = {"all": tk, "paid": tk[tk["status"] == "PAID"], "deduplicated": tk.drop_duplicates(),
             "machines": tk[tk["machine"] != "PHONE"], "phone": tk[tk["machine"] == "PHONE"]}
    for code in tk["car_park_code"].unique():
        reads[code] = tk[tk["car_park_code"] == code]
    means = {k: round(float(x["h"].mean()), 3) for k, x in reads.items()}
    check("DIS the town tickets' mean stay is 1.9 hours to one decimal under every read",
          all(1.85 <= x < 1.95 for x in means.values()), means)
    check("DIS no honeypot car park in the ticket extract",
          not set(tk["car_park"]) & set(reg["name"]) and len(tk) >= 500, len(tk))
    cal = pd.read_csv(path(FN["calendar"]), dtype=str)
    check("DIS the calendar covers the season, 153 days", len(cal) == 153)
    check("REAL the register lists car parks outside the scheme with no controller",
          ((reg["scheme"] == "no") & (reg["controller"] == "")).sum() >= 3)
    with zipfile.ZipFile(path(sheets.FILES["gateways"])) as z:
        xml = " ".join(z.read(n).decode("utf-8", "replace") for n in z.namelist() if n.endswith(".xml"))
    check("NF the gateway register carries no load, ranking or traffic figure",
          not re.search(r"users|load|module|rank|traffic|vehicles", xml, re.I))

    # ------------------------------------------------------------------------------------------- the goldens
    gold = os.path.join(TASK, "golden")
    check("GOLDEN exactly the two requested files", sorted(os.listdir(gold)) == sorted(deliver.FILES.values()),
          sorted(os.listdir(gold)))
    gc = pd.read_csv(os.path.join(gold, deliver.FILES["csv"]))
    ok = True
    for _, r in gc.iterrows():
        m = "%s %s" % (r["valley"], r["end"])
        ok &= int(r["users_season_day"]) == int(round(F["members"][m])) and int(r["modules"]) == F["modules"][m]
        ok &= [int(r["users_low"]), int(r["users_high"])] == [int(x) for x in F["member_band_print"][m]]
        if m in F["busiest"]:
            ok &= int(r["busiest_hour_users"]) == int(round(F["busiest"][m]))
        else:
            ok &= pd.isna(r["busiest_hour_users"])
    check("GOLDEN the CSV's figures are figures.json's", ok and len(gc) == 8)
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    check("BLOCKS four blocks and no stump answer yet", all(h in sub for h in (
        "## Final Recommendation", "## Supplementary Questions", "## Critical Components", "## Step-by-Step")) and
        "How is each model stumped" not in sub)
    every = "".join(open(os.path.join(HERE, f), encoding="utf-8").read() for f in os.listdir(HERE) if f.endswith(".py"))
    check("REAL no em dash in the submission or the generator", chr(0x2014) not in sub and chr(0x2014) not in every)

    print("%s  task31 checks: %d, %d FAIL" % ("FAIL" if FAILS else "PASS", COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
