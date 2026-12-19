"""Writes the pack (target/), the two deliverables (golden/), the figures, the metadata and the archives.

    python3 build.py                 the task folder: target/, golden/, target.zip, golden.zip, figures.json,
                                     metadata.json
    python3 build.py --out DIR       the same files under DIR only (the rebuild check)

The world is drawn by world.World() around core.py's state; every record below is one of its records.
"""
import argparse
import csv
import datetime as dt
import json
import os
import shutil
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
REPO = os.path.dirname(TASK)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import numpy as np  # noqa: E402

import core  # noqa: E402
import docs  # noqa: E402
import munis  # noqa: E402
import postprocess  # noqa: E402
import world  # noqa: E402

UTC = dt.timezone.utc
REF, READ, CUT, ASOF = world.REF, world.READ, world.CUT, world.ASOF
REGNAME = core.REGIONS

FILES = {
    "parts": "KN_deli_stavb_stanovanjski_20260112.csv",
    "placement": "household_placement_20260112.csv",
    "provisional": "provisional_count_occupied_dwellings_2026.xlsx",
    "postings": "CRP_postings_ue_eup_20260113_20261130.csv",
    "civil": "civil_status_weekly_batches_202512_202611.csv",
    "foreign": "foreigners_permanent_residence_batches_2026.xml",
    "referrals": "residence_verification_referrals_items.csv",
    "procedures": "residence_verification_procedures.csv",
    "visits": "inspection_campaign_2026_visit_log.csv",
    "areas": "area_checks_programme_2026.xlsx",
    "report": "IRSNZ_campaign_report_registered_residence_2026.pdf",
    "changelog": "KN_change_log_parts_20250101_20261130.csv",
    "returns": "completions_returns_2025.xlsx",
    "decisions": "municipal_decisions_use_change_demolition_2024_2026.csv",
    "accom": "accommodation_establishments_register_20261130.csv",
    "annex": "settlement_2025_annex_stock_and_items.xlsx",
    "nopart": "addresses_registered_persons_no_dwelling_part_20260112.csv",
    "circular": "circular_housing_equalization_settlement_2026.docx",
    "note": "note_on_occupied_dwellings_count_for_equalization.pdf",
    "codes": "code_lists.xlsx",
    "pop": "population_by_municipality_quarterly_2025_2026.csv",
    "permits": "building_permits_issued_monthly_2025_2026.csv",
    "sales": "ETN_dwelling_transactions_2025.csv",
}
GOLDEN = {"statement": "settlement_statement_occupied_dwellings_2026.docx",
          "items": "settlement_items_dwellings_added_removed.csv"}
ANALYST = "Irena Hribernik"
CHECKER = "Domen Kastelic"


def d_si(d):
    return "" if d is None else "%02d.%02d.%04d" % (d.day, d.month, d.year)


def d_iso(d):
    return "" if d is None else d.isoformat()


def dn_s(v):
    return "" if v is None or v < 0 else str(int(v))


def wcsv(path, header, rows, delim=",", crlf=False):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delim, lineterminator="\r\n" if crlf else "\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)
    return len(rows)


def thursday_on_or_after(d):
    return d + dt.timedelta(days=(3 - d.weekday()) % 7)


CAL = np.random.default_rng(core.SEED + 9)      # births posted before the child's household is formed


def office_day(d, not_before=None):
    """An office's record date drawn on its working days (world.office): a date on a working day stands, one on a
    day off is drawn among the working days of its week."""
    if d is None or d > CUT + dt.timedelta(days=40):
        return d
    return world.office(d, not_before=not_before)


BATCH_POSTED = {}


def batch_posted(b):
    """The day a weekly civil status batch is posted: its Thursday, or where that is a day off, a working day of
    the same week drawn once for the batch."""
    if b not in BATCH_POSTED:
        BATCH_POSTED[b] = world.office(b)
    return BATCH_POSTED[b]


# ---------------------------------------------------------------------------------------------------- the records
def write_records(W, T):
    mt = {m["code"]: m for m in W.mt}
    n = {}
    # (1) building parts in the frame at the reading
    parts = sorted(W.parts, key=lambda p: (p["ko"], p["bno"], p["pno"]))
    rows = []
    for p in parts:
        rows.append(["%04d" % p["ko"], p["bno"], p["pno"], p["addr"], dn_s(p["dn"]), p["use"],
                     "" if p["area"] is None else ("%.1f" % p["area"]).replace(".", ","), p["year"], p["owner"],
                     p["pred"]])
    n["parts"] = wcsv(os.path.join(T, FILES["parts"]),
                      ["KO_ID", "ST_STAVBE", "ST_DELA_STAVBE", "EID_HISNA_STEVILKA", "ST_STANOVANJA", "DEJANSKA_RABA",
                       "UPORABNA_POVRSINA", "LETO_IZGRADNJE", "LASTNIK1_KLJUC", "PREDHODNI_DEL"], rows, ";", True)
    # (2) the Office's placement
    hh = sorted(W.households, key=lambda h: (h["ko"], h["bno"], h["pno"], h["hid"]))
    rows = [[h["hid"], "%04d" % h["ko"], h["bno"], h["pno"], h["addr"], h["members"], h["basis"]] for h in hh]
    n["placement"] = wcsv(os.path.join(T, FILES["placement"]),
                          ["household_id", "ko_id", "building_no", "part_no", "address_id", "members",
                           "placement_basis"], rows)
    # (4) postings: ids in time order, reversals pointing at the posting they reverse
    ps = sorted(W.postings, key=lambda p: (p["time"], p["person"]))
    pid = 4812306
    tok = {}
    rng = np.random.default_rng(core.SEED + 4)
    for p in ps:
        pid += 1 + int(rng.random() < 0.18) + int(rng.random() < 0.03) * 3
        p["_id"] = pid
        if p.get("_is") == "orig":
            tok[p["_tok"]] = pid
    rows = []
    for p in ps:
        rev = tok[p["_tok"]] if p.get("_is") == "rev" else ""
        rows.append([p["_id"], p["time"].strftime("%Y-%m-%dT%H:%M:%S"), p["channel"], p["ue"], p["person"], p["hid"],
                     p["role"], p["etype"], d_iso(p["edate"]), p["old"] or "", p["new"] or "",
                     "" if p["dn"] in (None, -1) else p["dn"], p["consent"] or "", rev])
    n["postings"] = wcsv(os.path.join(T, FILES["postings"]),
                         ["posting_id", "posted_at", "channel", "admin_unit", "person_key", "household_id",
                          "household_role", "event_type", "event_date", "old_address_id", "new_address_id",
                          "dwelling_no", "consent_key", "reverses_posting_id"], rows)
    # (5) civil status weekly batches
    cs = []
    for c in W.civil:
        rec = c["received"]
        if rec == READ:
            rec = READ + dt.timedelta(days=1)
        b = thursday_on_or_after(rec)
        if b < dt.date(2025, 12, 4) or b > CUT:
            continue
        cs.append((b, c))
    cs.sort(key=lambda x: (x[0], x[1]["event"], x[1]["date"], x[1]["person"]))
    rows = []
    wk = {}
    for b, c in cs:
        wk.setdefault(b, len(wk) + 1)
        # a birth posted before the child's household is formed in the register carries no household number
        hid = "" if c["event"] == "BIRTH" and CAL.random() < 0.021 else c["hid"]
        rows.append(["%d/%02d" % (b.isocalendar()[0], b.isocalendar()[1]), d_si(batch_posted(b)), c["event"],
                     d_si(c["date"]),
                     "TUJINA" if c["place"] == "ABROAD" else "RS", c["person"], hid, c["addr"]])
    n["civil"] = wcsv(os.path.join(T, FILES["civil"]),
                      ["batch_week", "batch_posted", "event", "event_date", "place_of_event", "person_key",
                       "household_id", "address_id"], rows)
    # (6) foreigners' office batches
    fb = {}
    for f in W.foreign:
        fb.setdefault(f["batch"], []).append(f)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<PrijavaStalnegaPrebivalisca xmlns="urn:mnz:crp:izmenjava:tujci:1" sistem="MNZ-TUJCI" '
           'obdobje="2026">']
    nrec = 0
    for b in sorted(fb):
        recs = sorted(fb[b], key=lambda f: (f["hid"], f["role"], f["person"]))
        out.append('  <Paket oznaka="TUJ-%s" datumPrenosa="%s" steviloZapisov="%d">' % (
            b.strftime("%Y%m"), b.isoformat(), len(recs)))
        for f in recs:
            out.append("    <Zapis>")
            out.append("      <KljucOsebe>%s</KljucOsebe>" % f["person"])
            out.append("      <Gospodinjstvo vloga=\"%s\">%d</Gospodinjstvo>" % (f["role"], f["hid"]))
            out.append("      <EidHisnaStevilka>%d</EidHisnaStevilka>" % f["addr"])
            out.append("      <KljucSoglasje>%s</KljucSoglasje>" % escape(str(f["consent"])))
            out.append("      <DatumPrebivanjaOd>%s</DatumPrebivanjaOd>" % f["from"].isoformat())
            out.append("      <VrstaDovoljenja>%s</VrstaDovoljenja>" % f["permit"])
            out.append("    </Zapis>")
            nrec += 1
        out.append("  </Paket>")
    out.append("</PrijavaStalnegaPrebivalisca>")
    with open(os.path.join(T, FILES["foreign"]), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    n["foreign"] = nrec
    # (7) referrals and their items
    for x in W.referrals:       # lodged and item drawn on working days (core's orders, world's other referrals)
        assert world.is_workday(x["lodged"]) and world.is_workday(x["idate"]) and x["idate"] < x["lodged"], x
    rf = sorted(W.referrals, key=lambda x: (x["lodged"], x["refno"], x["person"]))
    rows = [[x["refno"], d_si(x["lodged"]), x["ue"], x["by"], x["person"], x["addr"], dn_s(x["dn"]), x["item"],
             d_si(x["idate"]), x["reason"] or "", d_si(x["left"])] for x in rf]
    n["referrals"] = wcsv(os.path.join(T, FILES["referrals"]),
                          ["referral_no", "lodged", "admin_unit", "referred_by", "person_key", "address_id",
                           "dwelling_no", "item", "item_date", "post_reason_code", "tenant_left_date"], rows)
    # (8) procedures
    for x in W.procedures:      # drawn on working days in world
        for k in ("opened", "decided", "appeal_date"):
            assert x[k] is None or world.is_workday(x[k]), x
    pr = sorted(W.procedures, key=lambda x: (x["opened"], x["procno"], x["person"]))
    rows = [[x["procno"], x["ue"], x["person"], "" if x["hid"] is None else x["hid"], x["addr"], dn_s(x["dn"]),
             d_iso(x["opened"]), d_iso(x["decided"]), x["outcome"], d_iso(x["nlf"]), x["appeared"], x["appeal"],
             x["appeal_result"] or "", d_iso(x["appeal_date"])] for x in pr]
    n["procedures"] = wcsv(os.path.join(T, FILES["procedures"]),
                           ["procedure_no", "admin_unit", "person_key", "household_id", "address_id", "dwelling_no",
                            "opened", "decided", "outcome", "not_resident_from", "person_appeared", "appeal_lodged",
                            "appeal_result", "appeal_decided"], rows)
    # (9) visits
    vs = sorted(W.visits, key=lambda v: (v["date"], v["time"], v["order"], v["call"]))
    rows = [[v["order"], v["basis"], v["ue"], v["mun"], "%04d" % v["ko"], v["bno"], v["pno"], v["addr"], dn_s(v["dn"]),
             v["call"], "%s %s" % (d_si(v["date"]), v["time"]), v["result"], v["found"] or "", d_si(v["moved_in"]),
             v["stmt_by"] or "", v["stmt_month"].strftime("%m/%Y") if v["stmt_month"] else "",
             v["stmt_person"] or "", v["inspector"]] for v in vs]
    n["visits"] = wcsv(os.path.join(T, FILES["visits"]),
                       ["order_ref", "order_basis", "admin_unit", "municipality", "ko_id", "building_no", "part_no",
                        "address_id", "dwelling_no", "call_no", "called_at", "result", "found_at_call",
                        "occupants_moved_in", "statement_by", "statement_month", "statement_about_person",
                        "inspector"], rows)
    # (12) change log
    for c in W.changelog:       # step 3's events carry core's posting day; the rest are drawn on working days here
        c["posted"] = office_day(c["posted"], not_before=c["edate"])
    cl = sorted([c for c in W.changelog if c["posted"] <= CUT],
                key=lambda c: (c["posted"], c["ko"], c["bno"], c["pno"], c["type"]))
    rows = []
    seq = 731_000
    for c in cl:
        seq += 1 + int(rng.random() < 0.22)
        rows.append([seq, d_si(c["posted"]), c["type"], d_si(c["edate"]), "%04d" % c["ko"], c["bno"], c["pno"],
                     c["addr"], dn_s(c["dn"]), c["parcel"], c["pred"], c["succ"], c["use_new"]])
    n["changelog"] = wcsv(os.path.join(T, FILES["changelog"]),
                          ["ID_SPREMEMBE", "DATUM_VPISA", "VRSTA_SPREMEMBE", "DATUM_DOGODKA", "KO_ID", "ST_STAVBE",
                           "ST_DELA_STAVBE", "EID_HISNA_STEVILKA", "ST_STANOVANJA", "PARCELA", "PREDHODNI_DEL",
                           "NASLEDNJI_DEL", "NOVA_RABA"], rows, ";", True)
    # (14) decisions
    for d in W.decisions:
        d["decided"] = office_day(d["decided"])
        d["effective"] = office_day(d["effective"])
        if d["decided"] > d["effective"]:
            d["decided"] = d["effective"]
    de = sorted([d for d in W.decisions if d["decided"] <= CUT],
                key=lambda d: (d["decided"], d["mun"], d["ko"], d["bno"]))
    rows = []
    for k, d in enumerate(de):
        rows.append(["%s-%d/%d" % ("351" if d["type"] != "DEMOLITION_NOTICE" else "354", 40 + (k * 37) % 9000,
                                   d["decided"].year),
                     d["mun"], mt[d["mun"]]["name"], d["type"], d_iso(d["decided"]), d_iso(d["effective"]),
                     "%04d" % d["ko"], d["bno"], "" if d["pno"] is None else d["pno"], d["parcel"], d["addr"] or ""])
    n["decisions"] = wcsv(os.path.join(T, FILES["decisions"]),
                          ["decision_no", "municipality_code", "municipality", "decision_type", "decided",
                           "effective_from", "ko_id", "building_no", "part_no", "parcel_no", "address_id"], rows)
    # (15) accommodation
    for a in W.accom:
        a["reg"] = office_day(a["reg"])
        a["dereg"] = office_day(a["dereg"], not_before=a["reg"] + dt.timedelta(days=1) if a["dereg"] else None)
        if a["dereg"] is not None and a["dereg"] > CUT:
            a["dereg"] = None
    ac = sorted([a for a in W.accom if a["reg"] <= CUT], key=lambda a: (a["reg"], a["mun"], a["addr"]))
    rows = []
    rid = 100_000
    for a in ac:
        rid += 1 + int(rng.random() < 0.3)
        rows.append(["NO-%d" % rid, a["mun"], a["type"], a["unit"], a["addr"], dn_s(a["dn"]), a["units"], a["beds"],
                     d_si(a["reg"]), d_si(a["dereg"])])
    n["accom"] = wcsv(os.path.join(T, FILES["accom"]),
                      ["establishment_id", "municipality_code", "establishment_type", "unit_type", "address_id",
                       "dwelling_no", "units", "beds", "registered", "deregistered"], rows)
    # (17) addresses with registered persons and no dwelling part
    npa = sorted(W.nopart, key=lambda x: (x["mun"], x["addr"], x["dn"]))
    rows = [[x["mun"], x["addr"], dn_s(x["dn"]), x["persons"], x["households"], d_iso(x["first"])] for x in npa]
    n["nopart"] = wcsv(os.path.join(T, FILES["nopart"]),
                       ["municipality_code", "address_id", "dwelling_no", "registered_persons", "households",
                        "earliest_registration"], rows)
    return n


# ---------------------------------------------------------------------------------------------------- the golden
def golden_items(W):
    """Every dwelling added or removed, with the item it is booked under."""
    out = {0: [], 1: []}
    cnt = {}
    for r in (0, 1):
        F = W.facts[r]
        s1, c1 = W.s1[r], F["c1"]
        rows13 = set(int(x) for x in F["rows13"])
        off = np.flatnonzero(c1["off"])
        for i in off:
            if int(i) in rows13:
                continue
            out[r].append(("VERIFIED_NOT_OCCUPIED", -1, F["loc1"][int(i)], True))
        w2 = W.w2[r]
        addr_only = w2["multi"] & ~w2["has_dn"]
        placed = ~addr_only | (w2["consent"] == 0) | (w2["n_e1"] > 0)
        for row in F["s2"]["rows"]:
            i = row["i"]
            if w2["status"][i] == 0 and placed[i]:
                out[r].append(("NEWLY_OCCUPIED_LATE_POSTING", 1, row["X"], True))
        for g in W.golden_rows:
            if g["region"] != r:
                continue
            if g["item"] == "vacated" or (g["item"] == "vacated_s2" and not placed[g["i"]]):
                out[r].append(("VACATED_LATE_POSTING", -1, g["loc"], True))
        e = W.w3[r]
        lack, occ, sign = F["lack"], e["occ"], e["sign"]
        for i in np.flatnonzero((lack & occ & (sign > 0)) | F["is_late"]):
            out[r].append(("IN_STOCK_NOT_IN_REGISTER", 1, F["ev_loc"][int(i)], False))
        for i in np.flatnonzero(lack & occ & (sign < 0)):
            out[r].append(("LEFT_STOCK_STILL_IN_REGISTER", -1, F["ev_loc"][int(i)], True))
        c = {}
        for it in out[r]:
            c[it[0]] = c.get(it[0], 0) + 1
        cnt[r] = c
    return out, cnt


def write_golden_csv(W, G, path):
    mt = {m["code"]: m for m in W.mt}
    rows = []
    for r in (0, 1):
        for item, ch, loc, in_frame in G[r]:
            rows.append([REGNAME[r], loc["mun"], mt[loc["mun"]]["name"], item, ch, loc["addr"], dn_s(loc["dn"]),
                         "%04d" % loc["ko"] if in_frame else "", loc["bno"] if in_frame else "",
                         loc["pno"] if in_frame else ""])
    order = {"VERIFIED_NOT_OCCUPIED": 0, "NEWLY_OCCUPIED_LATE_POSTING": 1, "VACATED_LATE_POSTING": 2,
             "IN_STOCK_NOT_IN_REGISTER": 3, "LEFT_STOCK_STILL_IN_REGISTER": 4}
    rows.sort(key=lambda x: (x[0], order[x[3]], x[1], x[5], x[6]))
    return wcsv(path, ["cohesion_region", "municipality_code", "municipality", "item", "change", "address_id",
                       "dwelling_no", "ko_id", "building_no", "part_no"], rows)


# ---------------------------------------------------------------------------------------------------- figures
def core_figures():
    """The figures as core.py's own functions give them (not the world's records)."""
    rng = np.random.default_rng(core.SEED)
    prov = [int(c.sum()) for c in core.municipalities(rng)]
    w1 = [core.step1_world(rng, r) for r in (0, 1)]
    w2 = [core.step2_world(rng, r) for r in (0, 1)]
    w3 = [core.step3_world(rng, r) for r in (0, 1)]
    g3 = [core.step3_counts(w) for w in w3]
    both = [int(rng.binomial(g3[r][2], 0.08)) for r in (0, 1)]
    late = [int(rng.poisson((18, 12)[r])) for r in (0, 1)]
    out = {}
    for r in (0, 1):
        g2 = core.step2_counts(w2[r])
        f = {"provisional": prov[r], "visited": w1[r]["visited"], "found": w1[r]["found"],
             "off": w1[r]["off"], "after": w1[r]["after"], "visit_only": w1[r]["visit_only"],
             "disagree": w1[r]["disagree"], "struck_before": w1[r]["flags"][0], "second_order": w1[r]["flags"][1],
             "appeared_appeal": w1[r]["flags"][2], "newly": g2[0], "vacated": g2[1],
             "lacked": g3[r][1] + late[r], "left": g3[r][2], "both": both[r], "late": late[r]}
        f["settled"] = prov[r] - f["off"] + f["newly"] - f["vacated"] + f["lacked"] - f["left"] + f["both"]
        f["due"] = core.due(f["settled"], prov[r])
        f["advance_basis"] = round(core.ADVANCE_SHARE * prov[r], 2)
        f["class"] = int(f["due"] // core.CLASS_STEP_EUR)
        out[REGNAME[r]] = f
    return out


# the graded bands: 3 per cent each side of the golden, widened to the defensible forms' spread (core's battery)
BANDS = {"F1a": ((2003, 2127), (1702, 1808)), "F1b": ((1597, 1720), (1171, 1273)),
         "F2a": ((2020, 2144), (1673, 1777)), "F2b": ((946, 1032), (1061, 1127)),
         "F3b": ((1240, 1316), (1100, 1168)), "F3c": ((637, 677), (342, 364))}


def write_figures(CF, n):
    """figures.json: the golden figures as core.py's functions give them, and core.py's printed blocks (the
    routes against the classes, the valid routes, the rubric), line by line with the numbers in each."""
    import contextlib
    import io
    import re
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            core.main()
        except SystemExit as e:
            assert not e.code, "core.py does not pass"
    lines = [x.rstrip() for x in buf.getvalue().splitlines() if x.strip()]
    nums = sorted({x for line in lines for x in re.findall(r"-?\d[\d,]*(?:\.\d+)?", line)})
    Zn, Vn = REGNAME
    fig = {"golden": CF, "rows": n, "core_lines": lines, "core_numbers": nums}
    for key, k in (("F1a", "off"), ("F1b", "after"), ("F2a", "newly"), ("F2b", "vacated"), ("F3b", "lacked"),
                   ("F3c", "left"), ("both", "both"), ("settled", "settled"), ("provisional", "provisional")):
        fig[key] = {r: CF[r][k] for r in REGNAME}
    fig["call"] = ["%s class %d" % (r, CF[r]["class"]) for r in REGNAME]
    fig["bands"] = {k: {REGNAME[0]: list(v[0]), REGNAME[1]: list(v[1])} for k, v in BANDS.items()}
    fig["derived"] = {r: {"net_postings": "%+d" % (CF[r]["newly"] - CF[r]["vacated"]),
                          "net_stock": "%+d" % (CF[r]["lacked"] - CF[r]["left"]),
                          "verification_net": CF[r]["off"] - CF[r]["both"],
                          "settled_eur": format(450 * CF[r]["settled"], ","),
                          "advances_eur": format(int(round(450 * 0.94 * CF[r]["provisional"])), ","),
                          "due_eur": format(int(round(CF[r]["due"])), ","),
                          "class_from": format(250000 * CF[r]["class"], ","),
                          "class_to": format(250000 * (CF[r]["class"] + 1), ","),
                          "room_dwellings": int(min(CF[r]["due"] - 250000 * CF[r]["class"],
                                                    250000 * (CF[r]["class"] + 1) - CF[r]["due"]) // 450)}
                      for r in REGNAME}
    import verify
    fig["pack_routes"] = verify.pack_routes(os.path.join(TASK, "target"))
    with open(os.path.join(HERE, "figures.json"), "w") as fh:
        json.dump(fig, fh, indent=1, sort_keys=True, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    write_effort(fig)


def write_effort(fig):
    """effort.json from the same objects: each pass's value is the route core.py prices for it."""
    rng = np.random.default_rng(core.SEED)
    core.municipalities(rng)
    [core.step1_world(rng, r) for r in (0, 1)]
    w2 = [core.step2_world(rng, r) for r in (0, 1)]
    w3 = [core.step3_world(rng, r) for r in (0, 1)]
    Zn, Vn = REGNAME
    short2 = [core.step2_counts(w2[r], "address") for r in (0, 1)]
    found = {r: fig["golden"][r]["found"] for r in REGNAME}
    bands = BANDS

    def tab(a, b):
        return {Zn: a, Vn: b}

    def res(rid, name, step, key, quick, careful, why=None, prec=None):
        g = fig[key]
        out = {"id": rid, "name": name, "graded_as": "Ask (%s)" % step, "step": step, "figure": key, "depends": [],
               "independent": {"step1": "the campaign's visit log and the case files",
                               "step2": "the register postings and the placement",
                               "step3": "the stock registers and last year's annex"}[step],
               "golden": g, "bands": {Zn: list(bands[key][0]), Vn: list(bands[key][1])},
               "passes": {"quick": quick, "thorough": g}}
        out["passes"]["careful"] = careful if why is None else {"value": careful, "grade": "missed", "why": why}
        if prec:
            out["precedent"] = prec
        return out
    s2why = ("the posting read alone: a household posted without a dwelling number stays at its address, so the "
             "dwellings the later counter records and the consenting owners' only parts place are never counted")
    s3why = ("the cadastre frame as read taken as the stock: the dwellings it lacked and the ones it still held after "
             "they left the stock are not looked for")
    results = [
        res("R1", "dwellings that come off on the case files", "step1", "F1a", tab(found[Zn], found[Vn]), fig["F1a"]),
        res("R2", "dwellings shown left on or after the reference date", "step1", "F1b", tab(0, 0), fig["F1b"]),
        res("R3", "dwellings newly occupied through late postings", "step2", "F2a", tab(short2[0][0], short2[1][0]),
            tab(short2[0][0], short2[1][0]), s2why, ["N27", "L44"]),
        res("R4", "dwellings vacated through late postings", "step2", "F2b", tab(short2[0][1], short2[1][1]),
            tab(short2[0][1], short2[1][1]), s2why, ["L11", "N27"]),
        res("R5", "occupied dwellings the cadastre frame lacks", "step3", "F3b", tab(0, 0), tab(0, 0), s3why,
            ["L107", "L70"]),
        res("R6", "occupied dwellings out of the stock", "step3", "F3c", tab(0, 0), tab(0, 0), s3why, ["L28", "L70"]),
    ]
    cls = lambda a, b: ["%s class %d" % (Zn, a), "%s class %d" % (Vn, b)]  # noqa: E731
    results.append({"id": "R7", "name": "the reserve class of each region", "graded_as": "Recommendation",
                    "figure": "call", "depends": ["R1", "R2", "R3", "R4", "R5", "R6"], "independent": "",
                    "golden": fig["call"], "ordered": True, "precedent": ["L11", "L70"],
                    "passes": {"quick": {"value": cls(25, 31), "grade": "missed",
                                         "why": "the provisional count less every finding of the campaign"},
                               "careful": {"value": cls(33, 37), "grade": "missed",
                                           "why": "both short routes: the posting read alone and the frame as the stock"},
                               "thorough": fig["call"]}})
    E = {"rubric": "v6", "profile": "each",
         "steps": {"step1": {"title": "dwellings that come off on the campaign's case files", "hard": False, "share": 20.0},
                   "step2": {"title": "dwellings newly occupied and vacated through late postings", "hard": True,
                          "share": 28.0},
                   "step3": {"title": "the 2025 stock account and its occupied dwellings", "hard": True, "share": 27.0}},
         "results": results,
         "hints": [{"sentence": "Many late arrivals are posted to an apartment building with no dwelling number, so each "
                                "household has to be placed in a dwelling before occupancy is counted",
                    "rescues": ["R4"]},
                   {"sentence": "The cadastre as read for the provisional count is not the housing stock on the "
                                "reference date", "rescues": []}],
         "routes": [{"name": "the golden", "answer": fig["call"], "golden": True},
                    {"name": "both short routes (the careful but hurried pass)", "answer": cls(33, 37)},
                    {"name": "step 2 short route alone", "answer": cls(34, 38)},
                    {"name": "step 3 short route alone", "answer": cls(35, 38)},
                    {"name": "direct: the provisional count less the findings", "answer": cls(25, 31)},
                    {"name": "rigorous standard route", "answer": cls(35, 38)},
                    {"name": "generous", "answer": cls(41, 45)}, {"name": "calibrated", "answer": cls(37, 39)},
                    {"name": "hedge", "answer": cls(36, 40)}, {"name": "cut-off", "answer": cls(34, 38)}],
         "forcing": {"kind": "set",
                     "golden_family": [{"name": "a later record or the owner's only part", "answer": fig["call"]},
                                       {"name": "with elimination", "answer": fig["call"]},
                                       {"name": "with a 30 day match", "answer": fig["call"]},
                                       {"name": "with a 90 day match", "answer": fig["call"]},
                                       {"name": "elimination and the 90 day match", "answer": fig["call"]}],
                     "perturbations": [{"input": "pairing window 90 days", "answer": fig["call"]},
                                       {"input": "pairing window 365 days", "answer": fig["call"]},
                                       {"input": "pairing on the parcel only", "answer": fig["call"]}]},
         "factorial": {"golden_answer": fig["call"], "reflex_route": {"answer": cls(33, 37)},
                       "judgments": [
                           {"id": "J1", "name": "placing late arrivals posted without a dwelling number", "kind": "stump",
                            "step": "step2", "precedent": ["N27", "L03"],
                            "dropped": {"answer": cls(34, 38), "results_moved": ["R3", "R4", "R7"]},
                            "alone": {"answer": cls(35, 38), "results_rescued": ["R3", "R4"]}},
                           {"id": "J2", "name": "the stock on the reference date by the account from last year's "
                                            "settlement", "kind": "stump", "step": "step3", "precedent": ["L70", "L44"],
                            "dropped": {"answer": cls(35, 38), "results_moved": ["R5", "R6", "R7"]},
                            "alone": {"answer": cls(34, 38), "results_rescued": ["R5", "R6"]}}]}}
    with open(os.path.join(HERE, "effort.json"), "w") as fh:
        json.dump(E, fh, indent=1)


SOURCES = {
    "parts": ("Real estate cadastre, building parts with a residential actual use, export as read for the provisional "
              "count (layout of the Surveying and Mapping Authority's building parts export)", "2026-01-12"),
    "placement": ("Statistical Office, placement of population register households in building parts", "2026-01-14"),
    "provisional": ("Statistical Office, provisional count of occupied dwellings supplied to the Budget Directorate",
                    "2026-01-26"),
    "postings": ("Central population register, postings by administrative unit counters and electronic filing",
                 "2026-12-01"),
    "civil": ("Civil status register, weekly batches of births and deaths posted to the population register",
              "2026-12-01"),
    "foreign": ("Foreigners' records, monthly batches of permanent residence registrations (exchange layout)",
                "2026-12-02"),
    "referrals": ("Administrative units, referrals to residence verification and their items", "2026-12-02"),
    "procedures": ("Administrative units, residence verification procedures", "2026-12-02"),
    "visits": ("Inspectorate for Internal Affairs, visit log of the 2026 campaign", "2026-12-03"),
    "areas": ("Inspectorate for Internal Affairs, programme of area checks 2026", "2026-10-30"),
    "report": ("Inspectorate for Internal Affairs, campaign report", "2026-12-04"),
    "changelog": ("Real estate cadastre, change log of building parts", "2026-12-01"),
    "returns": ("Statistical Office, construction completions returns 2025", "2026-04-17"),
    "decisions": ("Municipalities, decisions on change of use and demolition notices", "2026-12-03"),
    "accom": ("Register of accommodation establishments", "2026-12-01"),
    "annex": ("Statistical Office, annex of the 2025 settlement statement", "2025-12-18"),
    "nopart": ("Statistical Office, addresses with registered persons and no dwelling part at the reading",
               "2026-01-12"),
    "circular": ("Ministry of Finance, Budget Directorate, settlement circular", "2026-07-14"),
    "note": ("Statistical Office, note on the count supplied for the equalization", "2026-01-30"),
    "codes": ("Statistical Office, code lists", "2026-02-03"),
    "pop": ("Statistical Office, population by municipality, quarterly", "2026-11-20"),
    "permits": ("Statistical Office, building permits issued, monthly", "2026-11-25"),
    "sales": ("Surveying and Mapping Authority, register of real estate transactions, dwellings 2025", "2026-10-15"),
}


def write_metadata(n):
    files = []
    for k, name in FILES.items():
        src, pulled = SOURCES[k]
        files.append({"file": name, "source": src, "pull_date": pulled, "rows_or_pages": n.get(k),
                      "license": "Generated for this task from a simulation of the offices' processes; no real "
                                 "records. Free to use for evaluation.",
                      "how_made": "Generated locally by the task's simulation in the exporting system's layout; "
                                  "nothing downloaded."})
    meta = {"title": "Housing equalization settlement 2027: reserve class by cohesion region",
            "as_of": "2026-12-11",
            "decision": "the reserve class the 2027 budget holds for the housing equalization settlement in Zahodna "
                        "Slovenija and in Vzhodna Slovenija",
            "deliverables": ["settlement statement (Word document)",
                             "list of the dwellings added and removed (CSV)"],
            "distractor_files": [FILES["pop"], FILES["permits"], FILES["sales"]],
            "stated_inputs": {"reference date": "the start of 1 January 2026", "provisional reading": "12 January 2026",
                              "cut-off": "30 November 2026", "advances": "94 per cent of the provisional count",
                              "amount per occupied dwelling": "EUR 450", "reserve class step": "EUR 250,000"},
            "field_terms": {"occupied dwelling": "a dwelling in the housing stock in which at least one person with "
                                                 "registered permanent residence was living at the start of the "
                                                 "reference date",
                            "dwelling register": "the real estate cadastre's building parts with a residential use"},
            "modelled_on": "Slovenia's register-based housing statistics: the Surveying and Mapping Authority's "
                           "building parts and change log, the Ministry of the Interior's population register "
                           "postings, the register of accommodation establishments and the Statistical Office's "
                           "completions returns, at the 2021 register census's magnitudes",
            "files": files}
    with open(os.path.join(TASK, "metadata.json"), "w") as fh:
        json.dump(meta, fh, indent=1, ensure_ascii=False)


# ---------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or TASK
    T = os.path.join(out, "target")
    Gd = os.path.join(out, "golden")
    for d in (T, Gd):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    W = world.World()
    CF = core_figures()
    G, cnt = golden_items(W)
    for r in (0, 1):
        f = CF[REGNAME[r]]
        F = W.facts[r]
        assert F["prov"] == f["provisional"]
        exp = {"VERIFIED_NOT_OCCUPIED": f["off"] - f["both"], "NEWLY_OCCUPIED_LATE_POSTING": f["newly"],
               "VACATED_LATE_POSTING": f["vacated"], "IN_STOCK_NOT_IN_REGISTER": f["lacked"],
               "LEFT_STOCK_STILL_IN_REGISTER": f["left"]}
        assert cnt[r] == exp, (r, cnt[r], exp)
    n = write_records(W, T)
    n.update(docs.write_documents(W, T, CF, FILES))
    n["golden_items"] = write_golden_csv(W, G, os.path.join(Gd, GOLDEN["items"]))
    docs.write_statement(W, os.path.join(Gd, GOLDEN["statement"]), CF, ANALYST, CHECKER)
    # file times: each file's own save, exports at their export time
    stamps = docs.EXPORT_TIMES
    postprocess.own_mtimes(T, {FILES[k]: v for k, v in stamps.items() if k in FILES})
    postprocess.own_mtimes(Gd, {GOLDEN["items"]: dt.datetime(2026, 12, 10, 14, 52, tzinfo=UTC)})
    if a.out is None:
        write_figures(CF, n)
        write_metadata(n)
    if a.out is None:
        postprocess.zip_folder(T, os.path.join(TASK, "target.zip"), zone="Europe/Ljubljana")
        postprocess.zip_folder(Gd, os.path.join(TASK, "golden.zip"), zone="Europe/Ljubljana")
    print("built", out, json.dumps(n))


if __name__ == "__main__":
    main()
