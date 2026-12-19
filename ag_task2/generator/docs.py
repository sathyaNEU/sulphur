"""The pack's documents and workbooks, and the settlement statement, each as its office writes it."""
import collections
import csv
import datetime as dt
import os

import numpy as np
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Mm, Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

import core
import officepdf
import postprocess
import world

UTC = dt.timezone.utc
SURS = "Statisticni urad Republike Slovenije"
MF = "Ministrstvo za finance"
IRSNZ = "Inspektorat Republike Slovenije za notranje zadeve"
REGNAME = core.REGIONS


def T(y, mo, d, h, mi, s=0):
    return dt.datetime(y, mo, d, h, mi, s, tzinfo=UTC)


EXPORT_TIMES = {
    "parts": T(2026, 1, 12, 17, 41, 9), "placement": T(2026, 1, 14, 9, 12, 44), "postings": T(2026, 12, 1, 5, 17, 2),
    "civil": T(2026, 12, 1, 6, 3, 51), "foreign": T(2026, 12, 2, 7, 30, 18), "referrals": T(2026, 12, 2, 10, 5, 37),
    "procedures": T(2026, 12, 2, 10, 41, 3), "visits": T(2026, 12, 3, 8, 20, 26), "changelog": T(2026, 12, 1, 4, 48, 13),
    "decisions": T(2026, 12, 3, 12, 10, 55), "accom": T(2026, 12, 1, 2, 30, 40), "nopart": T(2026, 1, 12, 18, 5, 31),
    "pop": T(2026, 11, 20, 9, 30, 11), "permits": T(2026, 11, 25, 11, 2, 47), "sales": T(2026, 10, 15, 13, 44, 20),
}


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def fmt(n):
    return format(int(n), ",")


def eur(x):
    return "EUR " + format(int(round(x)), ",")


# ---------------------------------------------------------------------------------------------------- workbooks
def xlsx(path, sheets, creator, last_by, created, modified, title, company, widths=None):
    wb = Workbook()
    wb.remove(wb.active)
    for name, rows, head_row in sheets:
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(list(r))
        if head_row is not None:
            for c in ws[head_row + 1]:
                c.font = Font(bold=True)
                c.alignment = Alignment(wrap_text=True, vertical="top")
            ws.freeze_panes = ws.cell(row=head_row + 2, column=1)
        ncol = max((len(r) for r in rows), default=1)
        for j in range(ncol):
            col = ws.cell(row=1, column=j + 1).column_letter
            w = (widths or {}).get(name, {}).get(j)
            if w is None:
                lens = [len(str(r[j])) for r in rows[head_row or 0:][:400] if j < len(r) and r[j] is not None]
                w = min(48, max(9, (max(lens) if lens else 8) + 2))
            ws.column_dimensions[col].width = w
    wb.save(path)
    postprocess.normalize_ooxml(path, creator, last_by, iso(created), iso(modified), title=title, excel=True,
                                company=company)


# ---------------------------------------------------------------------------------------------------- PDF styles
def styles(base=9.2):
    return {
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, spaceBefore=4, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, spaceBefore=9, spaceAfter=4),
        "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=9.8, spaceBefore=6, spaceAfter=3),
        "p": ParagraphStyle("p", fontName="Helvetica", fontSize=base, spaceBefore=0, spaceAfter=5, alignment=4),
        "small": ParagraphStyle("small", fontName="Helvetica", fontSize=7.6, spaceBefore=0, spaceAfter=3),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=19, spaceBefore=40, spaceAfter=14),
        "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=11, spaceBefore=0, spaceAfter=6),
    }


def table(rows, widths_mm):
    return Table(rows, colWidths=[w / 25.4 * 72 for w in widths_mm])


# ---------------------------------------------------------------------------------------------------- the data views
def by_municipality(W):
    occ = collections.defaultdict(set)
    hh = collections.Counter()
    pers = collections.Counter()
    parts = collections.Counter()
    basis = collections.defaultdict(collections.Counter)
    for p in W.parts:
        parts[p["mun"]] += 1
    for h in W.households:
        occ[h["mun"]].add((h["ko"], h["bno"], h["pno"]))
        hh[h["mun"]] += 1
        pers[h["mun"]] += h["members"]
        basis[h["mun"]][h["basis"]] += 1
    return occ, hh, pers, parts, basis


def campaign_views(W):
    """Orders and findings by region and administrative unit, as the Inspectorate tallies them."""
    orders = {}
    for v in W.visits:
        o = orders.setdefault(v["order"], {"region": v["region"], "ue": v["ue"], "basis": v["basis"], "calls": 0,
                                           "last": None, "found": None, "mun": v["mun"], "stmt": 0,
                                           "date": v["date"], "first": v["date"],
                                           "reason": W.order_reason.get(v["order"], 0)})
        if v["result"] == "STATEMENT":
            o["stmt"] += 1
            continue
        o["calls"] += 1
        o["first"] = min(o["first"], v["date"])
        if o["last"] is None or v["call"] > o["last"][0]:
            o["last"] = (v["call"], v["result"], v["found"])
            o["date"] = v["date"]               # the day of the last call, which records the finding
    return orders


# ---------------------------------------------------------------------------------------------------- the documents
def write_documents(W, T_, CF, FILES):
    n = {}
    rng = np.random.default_rng(core.SEED + 11)
    mt = {m["code"]: m for m in W.mt}
    occ, hh, pers, parts, basis = by_municipality(W)
    codes_sorted = sorted(mt)

    # (3) the provisional count by municipality
    rows = [["Municipality code", "Municipality", "Statistical region", "Cohesion region", "Households placed",
             "Persons in placed households", "Occupied dwellings"]]
    for c in codes_sorted:
        m = mt[c]
        rows.append([c, m["name"], world_stat(m), REGNAME[m["region"]], hh[c], pers[c], len(occ[c])])
    cover = [["Occupied dwellings at 1 January 2026, provisional count by municipality"], [""],
             ["Supplied to: Ministry of Finance, Budget Directorate, for the 2027 housing equalization advances"],
             ["Supplied by: Statistical Office, register-based statistics unit"],
             ["Date of supply: 26 January 2026"], ["Prepared by: Sandi Rus"], [""],
             ["State of the sources at the reading"],
             ["Central population register: as read on 12 January 2026, persons with registered permanent residence"],
             ["Real estate cadastre, building parts with a residential actual use: export of 12 January 2026"],
             ["Placement of households in building parts: the Office's run of 14 January 2026"], [""],
             ["An occupied dwelling in this count is a building part with a residential actual use in which at least "
              "one household of persons with registered permanent residence is placed."],
             ["Households that could not be placed in a building part are not counted."],
             ["The count is the Office's working supply to the Directorate and is not a published statistical "
              "release."]]
    p = os.path.join(T_, FILES["provisional"])
    xlsx(p, [("Cover note", cover, None), ("By municipality", rows, 0)], "Sandi Rus", "Sandi Rus",
         T(2026, 1, 23, 13, 4), T(2026, 1, 26, 8, 47), "Occupied dwellings at 1 January 2026, provisional count",
         SURS, widths={"Cover note": {0: 110}})
    n["provisional"] = len(rows) - 1

    # (20) code lists
    mrows = [["Municipality code", "Municipality", "Statistical region code", "Statistical region", "Cohesion region",
              "Administrative unit"]]
    for c in codes_sorted:
        m = mt[c]
        mrows.append([c, m["name"], m["stat"], world_stat(m), REGNAME[m["region"]], m["ue"]])
    krows = [["KO code", "Municipality code"]]
    for c in codes_sorted:
        for k in W.ko_of[c]:
            krows.append(["%04d" % k, c])
    use = [["Actual use code", "Description", "Residential"],
           ["1110000", "Dwelling in a one-dwelling building", "yes"],
           ["1121000", "Dwelling in a two-dwelling building", "yes"],
           ["1122000", "Dwelling in a building with three or more dwellings", "yes"],
           ["1130000", "Dwelling in a residence for communities", "yes"],
           ["1100000", "Residential (code of the former classification, not yet recoded)", "yes"],
           ["1000000", "Building, residential (code of the former classification, not yet recoded)", "yes"],
           ["1212000", "Other short-stay accommodation", "no"],
           ["1220000", "Office and business premises", "no"],
           ["1230000", "Wholesale and retail premises", "no"],
           ["1274000", "Other non-residential premises", "no"]]
    post = [["Field", "Code", "Meaning"],
            ["channel", "UE", "Counter of an administrative unit"],
            ["channel", "EUPRAVA", "Electronic filing through the state portal"],
            ["household_role", "F", "Person forms the household"],
            ["household_role", "J", "Person joins the household"],
            ["household_role", "L", "Person leaves the household"],
            ["event_type", "REG_PERM", "Registration of permanent residence at the new address"],
            ["event_type", "MOVE", "Change of permanent residence address within the country"],
            ["event_type", "DEREG_ABROAD", "Deregistration on moving abroad"],
            ["event_type", "DN_SUPPL", "Dwelling number supplied for an existing registration"],
            ["event_type", "REVERSAL", "Posting reversed by the administrative unit"],
            ["consent_key", "", "Key of the owner or landlord who consented to the registration; the same key "
                                "scheme as the first-listed owner's key of the cadastre (LASTNIK1_KLJUC)"],
            ["KljucSoglasje", "", "In the foreigners' office records: key of the owner or landlord who consented to "
                                  "the registration; the same key scheme as consent_key"],
            ["placement_basis", "DN", "Placed by the dwelling number on the registration"],
            ["placement_basis", "OWN", "Placed by ownership of the building part"],
            ["placement_basis", "OFF", "Placed by the Office"]]
    refc = [["Field", "Code", "Meaning"],
            ["referred_by", "POST", "Post: official mail returned"],
            ["referred_by", "OWNER", "Owner or landlord"],
            ["referred_by", "AUTHORITY", "Another authority"],
            ["item", "RETURNED_MAIL", "Official mail returned to the sender"],
            ["item", "OWNER_NOTICE", "Owner's notice that the person no longer lives at the address"],
            ["item", "OFFICIAL_REQUEST", "Request of another authority"],
            ["post_reason_code", "MOVED", "Addressee has moved"],
            ["post_reason_code", "UNKNOWN", "Addressee unknown at the address"],
            ["post_reason_code", "REFUSED", "Acceptance refused"],
            ["post_reason_code", "NOT_COLLECTED", "Not collected within the period"],
            ["outcome", "STRUCK", "Registration struck from the register"],
            ["outcome", "DISCONTINUED", "Procedure discontinued"],
            ["outcome", "PENDING", "Procedure not yet decided"],
            ["appeal_result", "UPHELD", "Appeal upheld, decision annulled"],
            ["order_basis", "REFERRAL", "Visit ordered on a referral"],
            ["order_basis", "AREA", "Visit ordered under the programme of area checks"],
            ["result", "NO_ANSWER", "Nobody answered"],
            ["result", "NO_ACCESS", "No access to the dwelling"],
            ["result", "REGISTERED_FOUND", "A person registered at the address found living there"],
            ["result", "NONE_REGISTERED", "No person registered at the address found living there"],
            ["result", "STATEMENT", "Statement taken from a neighbour or building manager"],
            ["statement_month", "", core.STATEMENT_MONTH_MEANS]]
    logc = [["VRSTA_SPREMEMBE", "Meaning"],
            ["NEW_PART", "Building part entered"], ["DELETION", "Building part deleted"],
            ["DIVISION", "Building part entered by division of a part"],
            ["MERGER", "Building part merged into another"],
            ["USE_CHANGE_IN", "Actual use changed to residential"],
            ["USE_CHANGE_OUT", "Actual use changed from residential"],
            ["CORR_AREA", "Correction of usable area"], ["CORR_YEAR", "Correction of year built"],
            ["CORR_OWNER", "Correction of owner data"], ["CORR_GEOMETRY", "Correction of geometry"],
            ["CORR_ADDRESS_LINK", "Correction of the link to the house number"]]
    accc = [["Field", "Code", "Meaning"],
            ["unit_type", "WHOLE_DWELLING", "The whole dwelling is let to guests"],
            ["unit_type", "ROOMS", "Rooms let in a dwelling"],
            ["unit_type", "WHOLE_BUILDING", "The whole building is let to guests"],
            ["unit_type", "PITCHES", "Pitches"],
            ["decision_type", "USE_CHANGE_TO_DWELLING", "Change of use to a dwelling"],
            ["decision_type", "USE_CHANGE_FROM_DWELLING", "Change of use of a dwelling to another use"],
            ["decision_type", "USE_CHANGE_NONRESIDENTIAL", "Change of use between non-residential uses"],
            ["decision_type", "DEMOLITION_NOTICE", "Notice of completed demolition"]]
    p = os.path.join(T_, FILES["codes"])
    xlsx(p, [("Municipalities", mrows, 0), ("Cadastral municipalities", krows, 0), ("Actual use", use, 0),
             ("Register postings", post, 0), ("Verification", refc, 0), ("Cadastre changes", logc, 0),
             ("Accommodation and decisions", accc, 0)], "Jani Erjavec", "Jani Erjavec", T(2025, 3, 4, 10, 15),
         T(2026, 2, 3, 14, 22), "Code lists", SURS)
    n["codes"] = len(mrows) - 1

    # (13) construction completions returns 2025
    rows = [["Permit no.", "Municipality code", "Municipality", "KO code", "Parcel", "Address ID", "Type of works",
             "Building type", "Dwellings completed", "Usable area m2", "Completed"]]
    for r_ in sorted(W.returns, key=lambda x: (x["completed"], x["mun"], x["permit"])):
        rows.append([r_["permit"], r_["mun"], mt[r_["mun"]]["name"], "%04d" % r_["ko"], r_["parcel"],
                     r_["addr"] if r_["addr"] is not None else None, r_["kind"], r_["bkind"], r_["n"], r_["area"],
                     r_["completed"]])
    p = os.path.join(T_, FILES["returns"])
    xlsx(p, [("Returns", rows, 0)], "Jani Erjavec", "Sandi Rus", T(2026, 3, 2, 8, 5), T(2026, 4, 17, 15, 31),
         "Construction completions returns 2025", SURS)
    n["returns"] = len(rows) - 1

    # (16) last year's annex
    e_open = collections.Counter()
    for c in codes_sorted:
        e_open[c] = parts[c]
    for r in (0, 1):
        e = W.w3[r]
        F = W.facts[r]
        y25 = e["year"] == 2025
        p_read = e["posted"] <= core.D_READ
        p_prev = e["posted"] <= core.D_READ_PREV
        known = (e["posted"] <= core.D_CUT) | e["ret"] | e["mun"] | e["acc"]
        standing = ~y25 & ~p_prev
        for i in range(e["kind"].size):
            m = F["ev_mun"][i]
            if (y25[i] and p_read[i]) or (standing[i] and p_read[i]):
                e_open[m] -= int(e["sign"][i])
            if standing[i] and known[i]:
                e_open[m] += int(e["sign"][i])
    srows = [["Municipality code", "Municipality", "Cohesion region", "Dwelling stock settled at 1 January 2025"]]
    for c in codes_sorted:
        srows.append([c, mt[c]["name"], REGNAME[mt[c]["region"]], e_open[c]])
    kind_si = {"new house": "New one-dwelling building", "new flat": "New dwelling in a multi-dwelling building",
               "extension": "Extension", "change into housing": "Change of use to housing",
               "division": "Division of a dwelling", "back from accommodation": "Returned from tourist letting",
               "merger": "Merger of dwellings", "demolition": "Demolition",
               "to accommodation": "Let to tourists as a whole dwelling", "to business": "Change of use to business"}
    irows = [["Municipality code", "Event", "Change", "Event date", "Address ID", "Dwelling no.", "Part ID", "Held by"]]
    for it in sorted(W.annex_items, key=lambda x: (x["mun"], x["edate"], x["addr"])):
        irows.append([it["mun"], kind_si[it["kind"]], it["sign"], it["edate"], it["addr"],
                      it["dn"] if it["dn"] > 0 else None, it["pid"] or None, it["held"]])
    note = [["Settlement of the housing equalization for 2025, annex"], [""],
            ["Sheet 'Settled stock' gives the dwelling stock on which the 2025 settlement was made, by municipality."],
            ["Sheet 'Outstanding items' lists, dwelling by dwelling, the events to the stock booked in the 2025 "
             "settlement that the cadastre had not entered by the reading of 13 January 2025."],
            ["Prepared by Nives Bevc, register-based statistics unit; approved for sending on 18 December 2025."]]
    p = os.path.join(T_, FILES["annex"])
    xlsx(p, [("Annex", note, None), ("Settled stock", srows, 0), ("Outstanding items", irows, 0)], "Nives Bevc",
         "Nives Bevc", T(2025, 12, 9, 11, 26), T(2025, 12, 18, 9, 3), "Settlement 2025, annex", SURS,
         widths={"Annex": {0: 110}})
    n["annex"] = len(irows) - 1

    # (10) the programme of area checks
    orders = campaign_views(W)
    area_orders = collections.defaultdict(list)
    for o, v in orders.items():
        if v["basis"] == "AREA":
            area_orders[v["mun"]].append(v)
    arows = [["Area code", "Municipality code", "Municipality", "Administrative unit", "Proposed by", "Reason given",
              "Proposed on", "Programmed from", "Programmed to", "Dwellings listed"]]
    who = ["Municipality", "Administrative unit", "Police station", "Statistical Office", "Inspectorate"]
    why = {"Municipality": "Low use of municipal services at registered addresses",
           "Administrative unit": "Returned official mail at several addresses in the area",
           "Police station": "Addresses with many registered persons",
           "Statistical Office": "Dwellings with registered persons and no utility use",
           "Inspectorate": "Findings of earlier checks in the area"}
    k = 0
    for c in codes_sorted:
        lst = sorted(area_orders.get(c, []), key=lambda v: v["date"])
        j = 0
        while j < len(lst):
            size = int(rng.integers(18, 140))
            grp = lst[j:j + size]
            j += size
            k += 1
            pb = who[int(rng.integers(len(who)))]
            start = min(v["first"] for v in grp)
            prop = world.wd_before(start, int(rng.integers(30, 120)))
            end = world.wd_after(max(v["date"] for v in grp), int(rng.integers(5, 40)))
            if end > dt.date(2026, 11, 27):
                end = world.wd_draw(max(v["date"] for v in grp), dt.date(2026, 11, 27))
            arows.append(["OP-%s-%03d" % (c, k % 1000), c, mt[c]["name"], mt[c]["ue"], pb, why[pb], prop,
                          world.wd_before(start, int(rng.integers(1, 7))), end,
                          len(grp) + int(rng.integers(0, max(2, len(grp) // 3)))])
    p = os.path.join(T_, FILES["areas"])
    xlsx(p, [("Programme", arows, 0)], "Damir Sever", "Damir Sever", T(2025, 12, 15, 9, 40), T(2026, 10, 30, 12, 18),
         "Programme of area checks 2026", IRSNZ)
    n["areas"] = len(arows) - 1

    # (11) the Inspectorate's campaign report
    n["report"] = campaign_report(W, os.path.join(T_, FILES["report"]), orders)
    # (19) the Office's note
    n["note"] = office_note(W, os.path.join(T_, FILES["note"]), occ, hh, pers, parts, basis)
    # (18) the circular
    n["circular"] = circular(os.path.join(T_, FILES["circular"]))
    # the three files of the same offices
    n.update(other_files(W, T_, FILES, occ, pers))
    return n


def world_stat(m):
    import munis
    return munis.STAT[m["stat"]]


# ---------------------------------------------------------------------------------------------------- report
def campaign_report(W, path, orders):
    S = styles()
    story = [Paragraph("Inspectorate of the Republic of Slovenia for Internal Affairs", S["sub"]),
             Paragraph("Campaign of checks of registered permanent residence 2026", S["title"]),
             Paragraph("Report on the visits made from February to November 2026", S["sub"]),
             Spacer(1, 30),
             Paragraph("Ljubljana, 4 December 2026", S["p"]),
             Paragraph("Ref. 0610-38/2026-41", S["p"]),
             Paragraph("Prepared by Blanka Kosi, campaign coordinator, with the regional units", S["p"]),
             PageBreak()]
    story.append(Paragraph("Contents", S["h2"]))
    for t in ("1 Purpose of the campaign", "2 How visits were ordered", "3 How a visit was made and recorded",
              "4 Visits and findings by cohesion region", "5 Visits and findings by administrative unit",
              "6 Calls, access and statements", "7 What the findings describe", "8 Follow-up by the administrative units"):
        story.append(Paragraph(t, S["p"]))
    story.append(PageBreak())
    story.append(Paragraph("1 Purpose of the campaign", S["h2"]))
    story += [Paragraph(x, S["p"]) for x in (
        "The campaign checked whether persons with a registered permanent residence actually live at the address "
        "and in the dwelling where they are registered. It was carried out by the Inspectorate's regional units "
        "together with the administrative units, which decide on any change to the register.",
        "The campaign was planned in the autumn of 2025 on the basis of the experience of earlier checks, in which "
        "a large part of the visits made on referral found nobody registered at the address living there. Its "
        "results are reported to the Ministry of the Interior and are shared with the administrative units for "
        "their procedures.",
        "The report describes the visits made and what the inspectors found on the day of each visit. It does not "
        "describe the outcome of the procedures that the administrative units conducted afterwards, which are "
        "recorded in their own case files.")]
    story.append(Paragraph("2 How visits were ordered", S["h2"]))
    story += [Paragraph(x, S["p"]) for x in (
        "A visit was made on an order. An order was issued either on a referral (returned official mail, an "
        "owner's or landlord's notice, a request of another authority) or under the programme of area checks, in "
        "which each enumeration area was proposed by a municipality, an administrative unit, a police station, the "
        "Statistical Office or the Inspectorate itself, with the reason for the proposal. Every dwelling visited was "
        "therefore visited for a reason recorded on the order.",
        "Some dwellings were reached under two orders, for instance once on a referral and once under an area "
        "check. Each order is reported as a visit in the tables of this report.",
        "The shares in this report are shares of the dwellings visited. Because the dwellings were visited on "
        "referral or on proposal, the shares describe the visits made and are not estimates for a municipality, an "
        "administrative unit or a region.")]
    story.append(Paragraph("3 How a visit was made and recorded", S["h2"]))
    story += [Paragraph(x, S["p"]) for x in (
        "An inspector called at the dwelling up to three times on different days and at different hours. A call "
        "at which nobody answered or access was not possible was recorded and a further call was made. At the last "
        "call the inspector recorded whether a person registered at the address was found living there, and if not, "
        "whether other occupants were found and, where they said so, the date on which they moved in.",
        "Where nobody could be found, the inspector could take a statement from a neighbour or the building "
        "manager. A statement is recorded with the month it names and the registered person it is about. It is "
        "logged as a further entry of the order, numbered on from the order's calls, and may be taken on the day of "
        "the last call or on a later day.",
        "The visit log lists every call. The order reference ties the calls of one order together.")]
    story.append(PageBreak())
    # tables by region
    story.append(Paragraph("4 Visits and findings by cohesion region", S["h2"]))
    tab = [["Cohesion region", "Visits", "of them on referral", "under area checks", "No registered person found",
            "Share of visits"]]
    per = collections.defaultdict(lambda: [0, 0, 0, 0])
    per_ue = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for o in orders.values():
        if o["last"] is None:
            continue
        k = per[o["region"]]
        k[0] += 1
        k[1 if o["basis"] == "REFERRAL" else 2] += 1
        none = o["last"][1] == "NONE_REGISTERED"
        k[3] += none
        u = per_ue[(o["region"], o["ue"])]
        u[0] += 1
        u[1 if o["basis"] == "REFERRAL" else 2] += 1
        u[3] += none
        u[4] += o["stmt"] > 0
    for r in (0, 1):
        k = per[r]
        tab.append([REGNAME[r], fmt(k[0]), fmt(k[1]), fmt(k[2]), fmt(k[3]), "%.1f %%" % (100 * k[3] / k[0])])
    story.append(table(tab, [38, 22, 26, 26, 34, 26]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("A visit is one order completed at one dwelling. The share is the share of the visits "
                           "made in the region.", S["small"]))
    story.append(Paragraph("By basis of the order", S["h3"]))
    tab = [["Cohesion region", "Basis", "Visits", "No registered person found", "Share of visits"]]
    bb = collections.defaultdict(lambda: [0, 0])
    for o in orders.values():
        if o["last"] is None:
            continue
        x = bb[(o["region"], o["basis"])]
        x[0] += 1
        x[1] += o["last"][1] == "NONE_REGISTERED"
    for r in (0, 1):
        for b in ("REFERRAL", "AREA"):
            x = bb[(r, b)]
            tab.append([REGNAME[r], "On referral" if b == "REFERRAL" else "Area check", fmt(x[0]), fmt(x[1]),
                        "%.1f %%" % (100 * x[1] / max(1, x[0]))])
    story.append(table(tab, [40, 30, 26, 40, 30]))
    story.append(Paragraph("By month of the call that recorded the finding", S["h3"]))
    mm = collections.defaultdict(lambda: [0, 0])
    for o in orders.values():
        if o["last"] is None:
            continue
        x = mm[(o["region"], o["date"].month)]
        x[0] += 1
        x[1] += o["last"][1] == "NONE_REGISTERED"
    tab = [["Month", "Visits Zahodna", "Found none Zahodna", "Visits Vzhodna", "Found none Vzhodna"]]
    for mo in range(2, 12):
        tab.append([dt.date(2026, mo, 1).strftime("%B"), fmt(mm[(0, mo)][0]), fmt(mm[(0, mo)][1]),
                    fmt(mm[(1, mo)][0]), fmt(mm[(1, mo)][1])])
    story.append(table(tab, [30, 30, 36, 30, 36]))
    story.append(Paragraph("Each order is counted in the month of the call at which the finding was recorded. "
                           "Statements are not calls and are not counted here.", S["small"]))
    story.append(Paragraph("On referral, by the item referred", S["h3"]))
    tab = [["Cohesion region", "Item referred", "Visits", "No registered person found", "Share of visits"]]
    rb = collections.defaultdict(lambda: [0, 0])
    for o in orders.values():
        if o["last"] is None or o["basis"] != "REFERRAL":
            continue
        x = rb[(o["region"], o["reason"])]
        x[0] += 1
        x[1] += o["last"][1] == "NONE_REGISTERED"
    for r in (0, 1):
        for b, label in ((1, "Returned official mail"), (2, "Owner's or landlord's notice")):
            x = rb[(r, b)]
            tab.append([REGNAME[r], label, fmt(x[0]), fmt(x[1]), "%.1f %%" % (100 * x[1] / max(1, x[0]))])
    story.append(table(tab, [40, 44, 22, 40, 26]))
    story.append(Paragraph("Visits on referral are visits to dwellings about which the post or an owner had already "
                           "reported that the person might no longer live there, which is why they found nobody "
                           "registered far more often than area checks.", S["small"]))
    story.append(PageBreak())
    story.append(Paragraph("5 Visits and findings by administrative unit", S["h2"]))
    story.append(Paragraph("The administrative unit is the unit in whose area the dwelling lies.", S["p"]))
    tab = [["Cohesion region", "Administrative unit", "No registered person found", "Share of the unit's visits",
            "Share on referral", "Visits with a statement"]]
    for (r, ue) in sorted(per_ue, key=lambda x: (x[0], x[1])):
        u = per_ue[(r, ue)]
        tab.append([REGNAME[r], ue, fmt(u[3]), "%.1f %%" % (100 * u[3] / max(1, u[0])),
                    "%.1f %%" % (100 * u[1] / max(1, u[0])), fmt(u[4])])
    for j in range(1, len(tab), 34):
        story.append(table([tab[0]] + tab[j:j + 34], [32, 36, 28, 28, 24, 26]))
        story.append(PageBreak())
    story.append(Paragraph("6 Calls, access and statements", S["h2"]))
    calls = collections.Counter()
    res = collections.Counter()
    for v in W.visits:
        if v["result"] != "STATEMENT":
            calls[(v["region"], v["call"])] += 1
        res[(v["region"], v["result"])] += 1
    tab = [["Cohesion region", "First calls", "Second calls", "Third calls"]]
    for r in (0, 1):
        tab.append([REGNAME[r]] + [fmt(calls[(r, c)]) for c in (1, 2, 3)])
    story.append(table(tab, [44, 34, 34, 34]))
    story.append(Spacer(1, 8))
    tab = [["Cohesion region", "No answer", "No access", "Registered person found", "None registered found",
            "Statements"]]
    for r in (0, 1):
        tab.append([REGNAME[r]] + [fmt(res[(r, k)]) for k in ("NO_ANSWER", "NO_ACCESS", "REGISTERED_FOUND",
                                                               "NONE_REGISTERED", "STATEMENT")])
    story.append(table(tab, [38, 24, 24, 34, 34, 24]))
    story += [Spacer(1, 8)] + [Paragraph(x, S["p"]) for x in (
        "Calls without an answer were most frequent in the morning hours and in buildings with many dwellings. "
        "Where access to a building was not possible the regional unit asked the building manager for access before "
        "the next call.",
        "Statements were taken in a minority of visits. A statement names the m" + core.STATEMENT_MONTH_MEANS[1:] +
        "; the inspector does not check the statement against other records.")]
    story.append(PageBreak())
    story.append(Paragraph("7 What the findings describe", S["h2"]))
    story += [Paragraph(x, S["p"]) for x in (
        "A finding that no registered person lives in the dwelling describes the day of the visit. It does not "
        "establish since when the registered persons have not lived there, nor that they did not live there on any "
        "earlier date. Where other occupants were found, the inspector recorded the date on which they said they "
        "had moved in if they gave one.",
        "Findings are passed to the administrative unit, which opens a procedure for each registered person, hears "
        "the person where the person can be reached and decides. Only the administrative unit's decision changes "
        "the register.",
        "Some dwellings at which no registered person was found had already had their registrations struck before "
        "the visit; others were found empty under a second order. The visit log records each visit as made.")]
    story.append(Paragraph("8 Follow-up by the administrative units", S["h2"]))
    story += [Paragraph(x, S["p"]) for x in (
        "The administrative units received the findings in weekly lists. By the end of November 2026 they had "
        "decided most of the procedures opened on the campaign's findings; decisions, appearances of the persons and "
        "appeals are recorded in their case files.",
        "The Inspectorate will repeat the campaign in 2027 in the areas proposed by the municipalities and the "
        "administrative units. Proposals for the 2027 programme are accepted until 31 January 2027.")]
    story.append(PageBreak())
    story.append(Paragraph("Annex 1: visits by administrative unit and month of the call that recorded the finding", S["h2"]))
    um = collections.defaultdict(collections.Counter)
    for o in orders.values():
        if o["last"] is not None:
            um[(o["region"], o["ue"])][o["date"].month] += 1
    tab = [["Administrative unit"] + [dt.date(2026, mo, 1).strftime("%b") for mo in range(2, 12)]]
    for key in sorted(um):
        c = um[key]
        tab.append([key[1]] + [fmt(c[mo]) for mo in range(2, 12)])
    for j in range(1, len(tab), 30):
        story.append(table([tab[0]] + tab[j:j + 30], [40] + [13.5] * 10))
        story.append(Spacer(1, 4))
        story.append(Paragraph("Visits counted in the month of the call at which the order's finding was recorded.", S["small"]))
        if j + 30 < len(tab):
            story.append(PageBreak())
    story.append(PageBreak())
    story.append(Paragraph("Annex 2: calls by hour of the day", S["h2"]))
    hrs = collections.Counter()
    for v in W.visits:
        if v["result"] != "STATEMENT":
            hrs[(v["region"], int(v["time"][:2]))] += 1
    tab = [["Hour", "Calls Zahodna Slovenija", "Calls Vzhodna Slovenija"]]
    for hh_ in range(8, 20):
        tab.append(["%02d:00 to %02d:59" % (hh_, hh_), fmt(hrs[(0, hh_)]), fmt(hrs[(1, hh_)])])
    story.append(table(tab, [40, 45, 45]))
    story += [Spacer(1, 8), Paragraph("Calls after 17:00 were made mostly as second and third calls, to reach "
                                      "occupants who work during the day.", S["p"])]
    officepdf.build(path, story, "Campaign of checks of registered permanent residence 2026", "Blanka Kosi",
                    "Report on the visits made from February to November 2026", "IRSNZ, campaign report 2026",
                    T(2026, 12, 4, 10, 12), T(2026, 12, 4, 11, 3), page_of=True)
    return pages(path)


def pages(path):
    from pypdf import PdfReader
    return len(PdfReader(path).pages)


# ---------------------------------------------------------------------------------------------------- the note
def office_note(W, path, occ, hh, pers, parts, basis):
    S = styles(9.4)
    mt = {m["code"]: m for m in W.mt}
    story = [Paragraph("Statistical Office of the Republic of Slovenia", S["sub"]),
             Paragraph("The count of occupied dwellings supplied for the housing equalization", S["title"]),
             Paragraph("Note on sources, concepts and the placement of households, count at 1 January 2026",
                       S["sub"]), Spacer(1, 24), Paragraph("Ljubljana, 30 January 2026", S["p"]),
             Paragraph("Sandi Rus, register-based statistics unit", S["p"]), PageBreak()]
    sec = [
        ("1 Purpose", [
            "Each year the Office supplies the Ministry of Finance with a count of occupied dwellings by municipality "
            "at 1 January, on which the Ministry pays the advances of the housing equalization for the following "
            "year. This note describes how the count at 1 January 2026 was compiled: the sources and their states at "
            "the reading, the concepts used and how households were placed in building parts.",
            "The count is a working supply. It is compiled from the registers as they stood on the day they were "
            "read and is not revised by the Office after it is supplied."]),
        ("2 Sources and their states", [
            "Central population register. Persons with registered permanent residence and their households, as read "
            "on 12 January 2026. The register records the address of the permanent residence and, where it was given "
            "at registration, the dwelling number. Registrations, changes and deregistrations are posted by the "
            "administrative units at their counters and from electronic filings; births and deaths are posted from "
            "the civil status register; registrations of foreign nationals are posted from the foreigners' records.",
            "Real estate cadastre. Building parts with a residential actual use, as exported on 12 January 2026. "
            "Each part is identified by the cadastral municipality code, the building number and the part number, "
            "and carries the house number to which it is linked, the dwelling number where one is entered, the "
            "actual use, the usable area, the year of construction and the first-listed owner.",
            "Placement. The Office's run of 14 January 2026, which places each household of the population register "
            "in one building part. The households placed and the part in which each was placed are given in the "
            "placement file supplied with the count.",
            "Addresses at which persons with registered permanent residence were registered but at which the "
            "cadastre held no residential building part with the household's dwelling number are listed separately; "
            "these persons are not placed and their addresses are not counted."]),
        ("3 Concepts", [
            "Dwelling. A building part with a residential actual use (codes 1110000, 1121000, 1122000 and 1130000, "
            "and the codes 1100000 and 1000000 of the former classification that have not yet been recoded).",
            "Household. Persons registered at the same address who form one household in the population register; "
            "each household carries its own household number.",
            "Occupied dwelling. A dwelling in which at least one household is placed.",
            "Reference date. The count describes the state at the start of 1 January. The registers are read "
            "shortly afterwards; the reading of 12 January 2026 holds what had been posted by that day."]),
        ("4 Placement of households", [
            "A household is placed in one building part. Three bases are used, in this order, and the basis is "
            "recorded for each household placed.",
            "DN: the registration of a member of the household carries a dwelling number, and the address has a "
            "building part with that dwelling number.",
            "OWN: a member of the household is the first-listed owner of a building part at the address.",
            "OFF: the Office's own placement, used where the address has a single residential part, and otherwise "
            "from the placement of the household at the previous reading.",
            "A household for which none of the bases gives a part is not placed."]),
        ("5 Quality of the sources", [
            "Dwelling numbers are not entered for the parts of some older buildings with several dwellings; in "
            "these buildings households are placed by ownership or by the Office.",
            "Some parts still carry use codes of the former classification. They are residential and are counted.",
            "The usable area is missing for a small share of parts. Area is not used in the count."]),
        ("6 Use of the count", [
            "The count is used by the Ministry of Finance for the advances of the housing equalization. The "
            "settlement of the equalization is made by the Ministry on the count as the Ministry's circular lays it "
            "down; the Office prepares the settlement statement on the Ministry's request."]),
    ]
    for h, ps in sec:
        story.append(Paragraph(h, S["h2"]))
        story += [Paragraph(x, S["p"]) for x in ps]
    story.append(PageBreak())
    story.append(Paragraph("7 Tables", S["h2"]))
    story.append(Paragraph("Table 1: Placement bases by statistical region", S["h3"]))
    import munis
    sr = collections.defaultdict(collections.Counter)
    srd = collections.defaultdict(lambda: [0, 0, 0, 0])
    for c, m in mt.items():
        for k, v in basis[c].items():
            sr[m["stat"]][k] += v
        x = srd[m["stat"]]
        x[0] += parts[c]
        x[1] += len(occ[c])
        x[2] += hh[c]
        x[3] += pers[c]
    tab = [["Statistical region", "Households DN", "Households OWN", "Households OFF", "Households placed"]]
    for s in sorted(sr):
        c = sr[s]
        tab.append([munis.STAT[s], fmt(c["DN"]), fmt(c["OWN"]), fmt(c["OFF"]), fmt(sum(c.values()))])
    story.append(table(tab, [44, 30, 30, 30, 32]))
    story.append(Paragraph("Table 2: Building parts, occupied dwellings, households and persons by statistical region",
                           S["h3"]))
    tab = [["Statistical region", "Residential parts", "Occupied dwellings", "Households placed", "Persons"]]
    for s in sorted(srd):
        x = srd[s]
        tab.append([munis.STAT[s], fmt(x[0]), fmt(x[1]), fmt(x[2]), fmt(x[3])])
    story.append(table(tab, [44, 30, 30, 30, 32]))
    story.append(PageBreak())
    story.append(Paragraph("Table 3: Households placed by number of members and statistical region", S["h3"]))
    sz = collections.defaultdict(collections.Counter)
    for h_ in W.households:
        sz[mt[h_["mun"]]["stat"]][min(h_["members"], 5)] += 1
    tab = [["Statistical region", "1", "2", "3", "4", "5 or more"]]
    for s_ in sorted(sz):
        tab.append([munis.STAT[s_]] + [fmt(sz[s_][k]) for k in (1, 2, 3, 4, 5)])
    story.append(table(tab, [44, 24, 24, 24, 24, 24]))
    story += [Spacer(1, 8), Paragraph("Members are the persons with registered permanent residence in the household "
                                      "at the reading.", S["small"])]
    officepdf.build(path, story, "The count of occupied dwellings supplied for the housing equalization", "Sandi Rus",
                    "Sources, concepts and placement, count at 1 January 2026", "SURS, note on the count",
                    T(2026, 1, 29, 15, 20), T(2026, 1, 30, 9, 41), page_of=True)
    return pages(path)


# ---------------------------------------------------------------------------------------------------- the circular
def circular(path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(25)
    sec.top_margin, sec.bottom_margin = Mm(22), Mm(22)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)

    def h(t):
        p = doc.add_paragraph()
        r = p.add_run(t)
        r.bold = True
        r.font.size = Pt(12)
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)

    def para(t):
        p = doc.add_paragraph(t)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(6)
        return p

    p = doc.add_paragraph()
    p.add_run("REPUBLIC OF SLOVENIA\nMINISTRY OF FINANCE\nBudget Directorate").bold = True
    para("Zupanciceva 3, 1000 Ljubljana")
    para("Number: 4102-17/2026/3\nDate: 14 July 2026")
    para("To: the municipalities\nCopy: Statistical Office of the Republic of Slovenia")
    p = doc.add_paragraph()
    r = p.add_run("Circular on the settlement of the housing equalization for 2027 and the reserve for the amount due")
    r.bold = True
    r.font.size = Pt(13)
    para("This circular sets out how the housing equalization paid to the municipalities for 2027 is settled, what "
         "the count on which it is settled means, how the amount due on settlement is worked out and how the reserve "
         "for it is held in the 2027 budget. It replaces the circular of 9 July 2025 for the settlement of 2027 and "
         "later years.")
    h("1 The housing equalization")
    para("The housing equalization is a transfer to each municipality for every occupied dwelling in its area. It is "
         "paid in advances during the year and settled once the count of occupied dwellings is final. The amounts "
         "of each municipality are summed to the two cohesion regions, Zahodna Slovenija and Vzhodna Slovenija, for "
         "the purposes of the budget reserve.")
    para("The amount per occupied dwelling for 2027 is EUR 450.")
    h("2 The occupied dwelling and the reference date")
    para("An occupied dwelling is a dwelling in the housing stock in which at least one person with registered "
         "permanent residence was living at the start of 1 January 2026 (the reference date). The count is the "
         "state at the start of the reference date: what happens on or after 1 January 2026 does not change it.")
    para("The housing stock is every dwelling standing and in housing use on the reference date, whatever the year "
         "in which it was built or changed. The dwelling register is the real estate cadastre's register of "
         "building parts with a residential use. A whole dwelling registered as an accommodation establishment is "
         "out of the housing stock from the date of its registration; rooms let in a household's own dwelling do not "
         "take the dwelling out of the stock.")
    h("3 The provisional count and the advances")
    para("The advances for 2027 are paid on the provisional count of occupied dwellings that the Statistical Office "
         "supplied to the Budget Directorate in January 2026, compiled from the population register as read on 12 "
         "January 2026 with households placed in the dwelling register's building parts. The advances amount to 94 "
         "per cent of the provisional count multiplied by the amount per occupied dwelling.")
    h("4 The settlement count")
    para("The settlement is made on the count of occupied dwellings as it stands with everything posted to the "
         "registers or established by 30 November 2026 (the cut-off). Postings and findings made after the cut-off "
         "are taken into the settlement of the following year.")
    para("The Statistical Office draws up the settlement statement for each cohesion region in the following form, "
         "which the Budget Directorate books every year:")
    for t in ("(a) the provisional count;",
              "(b) less the dwellings that verification established were not lived in by anyone registered there on "
              "the reference date;",
              "(c) plus the dwellings that gained registered residents, and less the dwellings that lost them, through "
              "postings made after the provisional reading;",
              "(d) plus the dwellings in the housing stock on the reference date that the dwelling register lacked as "
              "the provisional count read it, and less the dwellings the register still held that had left the stock;",
              "(e) the settled count."):
        para(t).paragraph_format.left_indent = Mm(8)
    para("Each dwelling added or removed is listed with the item under which it is booked, so that the "
         "municipalities can check the statement against their own records.")
    h("5 Verification")
    para("Verification has established that a dwelling was not lived in on the reference date when the records of "
         "the case taken together show, for every person registered there at the provisional reading, that the "
         "person had stopped living there before 1 January 2026. The decision on the person's registration need not "
         "state the date.")
    para("A record that finds a person gone from the address shows how matters stood on the day the record was "
         "made. It shows when the person left only where it names the day or the month of leaving.")
    para("Where the records show that a person left on or after the reference date, where they show only how the "
         "dwelling stood on the day of the visit, or where they disagree on the date, the register stands and the "
         "dwelling is not taken off the count.")
    para("A dwelling in which nobody was registered at the provisional reading is not in the provisional count and "
         "is not taken off it.")
    h("6 Postings after the provisional reading")
    para("A posting made after the provisional reading counts when the event it records (a registration, a "
         "deregistration, a death) took place before the reference date. A posting that the register reverses is "
         "treated as never made.")
    para("A household is counted in the dwelling that the registers taken together show it occupies. A household "
         "whose dwelling they do not show is counted at its address and makes no dwelling newly occupied.")
    para("A dwelling loses its registered residents when every household counted in it at the provisional reading "
         "had gone before the reference date and no other household was counted in it on that date.")
    h("7 The housing stock")
    para("The stock items set the dwellings of the housing stock on the reference date against the dwelling "
         "register as the provisional count read it. A dwelling that was standing and in housing use on the "
         "reference date and that the register lacked is added when somebody with registered permanent residence "
         "was living in it on that date. A dwelling that the register still held although it had left the stock "
         "before the reference date (demolished, merged into another, changed to another use or let to tourists as "
         "a whole dwelling) is removed when it is in the provisional count.")
    para("A movement of the stock is booked on the date on which it happened, not on the date on which a register "
         "recorded it.")
    h("8 A dwelling two items touch")
    para("A dwelling that two items of the statement touch is booked once, under the first of these items in the "
         "order stock, postings, verification.")
    h("9 The amount due on settlement")
    para("The amount due to or from each municipality on settlement is the settled count multiplied by the amount "
         "per occupied dwelling, less the advances paid. The amounts of the municipalities are summed to the cohesion "
         "region. A negative amount is recovered from the municipality in the first quarter of 2028.")
    h("10 The reserve in the 2027 budget")
    para("The 2027 budget holds a reserve for the amount due in each cohesion region. The reserve is held in classes "
         "of EUR 250,000 of amount due: class k covers an amount due from EUR 250,000 times k up to the next limit, "
         "and an amount equal to a limit falls in the class that starts at that limit. The Budget Directorate "
         "allocates the reserve on the class of each region shown in the settlement statement.")
    tab = doc.add_table(rows=1, cols=3)
    tab.style = "Table Grid"
    tab.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, t in enumerate(("Class", "Amount due from (EUR)", "Up to (EUR)")):
        tab.rows[0].cells[j].text = t
    for k in range(24, 52):
        c = tab.add_row().cells
        c[0].text = str(k)
        c[1].text = format(250000 * k, ",")
        c[2].text = format(250000 * (k + 1), ",")
    para("")
    h("11 Timetable")
    tab = doc.add_table(rows=1, cols=2)
    tab.style = "Table Grid"
    for j, t in enumerate(("Step", "By")):
        tab.rows[0].cells[j].text = t
    for a, b in (("Cut-off for postings and findings", "30 November 2026"),
                 ("Settlement statement by cohesion region, signed, with the list of dwellings added and removed",
                  "15 December 2026"),
                 ("Reserve classes entered in the 2027 budget", "22 December 2026"),
                 ("Statements by municipality sent to the municipalities", "29 January 2027"),
                 ("Objections of the municipalities", "28 February 2027"),
                 ("Payment or recovery of the amounts due", "31 March 2028")):
        c = tab.add_row().cells
        c[0].text = a
        c[1].text = b
    para("")
    h("12 Objections")
    para("A municipality may object to its statement within the period above. An objection names the dwellings it "
         "concerns and the records on which it rests. Objections are settled by the Budget Directorate with the "
         "Statistical Office; an objection upheld is taken into the settlement of the following year.")
    h("13 Contact")
    para("Questions on this circular may be sent to the Budget Directorate, Division for transfers to local "
         "communities (gp.mf@gov.si).")
    para("")
    para("Kristijan Nemec\nHead of the Division for transfers to local communities")
    doc.core_properties.title = "Circular on the settlement of the housing equalization for 2027"
    doc.save(path)
    postprocess.normalize_docx(path, "Kristijan Nemec", "Kristijan Nemec", "2026-07-09T08:14:00Z",
                               "2026-07-14T10:52:00Z", 7, 188, 31, title="Circular on the settlement of the housing "
                               "equalization for 2027", company=MF)
    return 1


# ---------------------------------------------------------------------------------------------------- other files
def other_files(W, T_, FILES, occ, pers):
    rng = np.random.default_rng(core.SEED + 23)
    mt = {m["code"]: m for m in W.mt}
    n = {}
    rows = []
    for c in sorted(mt):
        base = pers[c]
        for q, (y, qq) in enumerate(((2025, 1), (2025, 2), (2025, 3), (2025, 4), (2026, 1), (2026, 2), (2026, 3))):
            perm = int(base * (1 + 0.0012 * (q - 4)) + rng.normal(0, max(3, base * 0.0009)))
            temp = int(perm * rng.uniform(0.018, 0.055))
            rows.append(["%dQ%d" % (y, qq), c, mt[c]["name"], "F" if y == 2025 else "P", perm + temp, perm, temp])
            if y == 2025 and qq >= 3 and rng.random() < 0.37:
                perm2 = perm + int(rng.normal(0, max(2, base * 0.0004)))
                rows.append(["%dQ%d" % (y, qq), c, mt[c]["name"], "R", perm2 + temp, perm2, temp])
    n["pop"] = write_csv(os.path.join(T_, FILES["pop"]), ["quarter_start", "municipality_code", "municipality",
                                                          "status", "population_total", "permanent_residents",
                                                          "temporary_residents"], rows)
    rows = []
    for c in sorted(mt):
        lam = max(0.2, len(occ[c]) / 900)
        for y in (2025, 2026):
            for mo in range(1, 13 if y == 2025 else 11):
                k = int(rng.poisson(lam))
                if k == 0 and rng.random() < 0.6:
                    continue
                d = int(rng.poisson(lam * 1.7))
                rows.append(["%d-%02d" % (y, mo), c, mt[c]["name"], k, d, round(float(d * rng.uniform(62, 118)), 1)])
    n["permits"] = write_csv(os.path.join(T_, FILES["permits"]), ["month", "municipality_code", "municipality",
                                                                  "permits_issued_residential",
                                                                  "dwellings_in_permits", "usable_area_m2"], rows)
    rows = []
    tid = 2_513_000
    for k in range(int(rng.poisson(5650))):
        c = sorted(mt)[int(rng.integers(len(mt)))]
        tid += 1 + int(rng.random() < 0.4)
        d = dt.date(2025, 1, 2) + dt.timedelta(days=int(rng.integers(0, 363)))
        area = round(float(rng.lognormal(4.1, 0.35)), 1)
        price = int(area * rng.lognormal(7.9 if mt[c]["region"] == 0 else 7.5, 0.25))
        rows.append(["%d" % tid, d.strftime("%d.%m.%Y"), c, mt[c]["name"], "%04d" % int(W.ko_of[c][0]),
                     str(rng.choice(["STANOVANJE", "STANOVANJE", "HISA"])), ("%.1f" % area).replace(".", ","),
                     price, int(rng.integers(1900, 2025)) if rng.random() > 0.07 else ""])
    n["sales"] = write_csv(os.path.join(T_, FILES["sales"]), ["ID_POSLA", "DATUM_SKLENITVE", "SIFRA_OBCINE",
                                                              "OBCINA", "KO_ID", "VRSTA_NEPREMICNINE",
                                                              "UPORABNA_POVRSINA", "POGODBENA_CENA_EUR",
                                                              "LETO_IZGRADNJE"], rows, ";")
    return n


def write_csv(path, head, rows, delim=","):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delim, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    return len(rows)


# ---------------------------------------------------------------------------------------------------- the statement
def write_statement(W, path, CF, analyst, checker):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(22)
    sec.top_margin, sec.bottom_margin = Mm(18), Mm(18)
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    Z, V = CF[REGNAME[0]], CF[REGNAME[1]]
    fp = sec.footer.paragraphs[0]
    fr = fp.add_run("SURS, settlement statement, housing equalization 2027     |     Page ")
    fr.font.size = Pt(7.5)
    officepdf._page_field(fp)

    def src(t):
        p = doc.add_paragraph()
        r = p.add_run(t)
        r.font.size = Pt(8)
        r.italic = True
        p.paragraph_format.space_after = Pt(8)

    def para(t, bold=False, size=None, after=5):
        p = doc.add_paragraph()
        r = p.add_run(t)
        r.bold = bold
        if size:
            r.font.size = Pt(size)
        p.paragraph_format.space_after = Pt(after)
        return p

    def grid(rows, widths):
        t = doc.add_table(rows=0, cols=len(rows[0]))
        t.style = "Table Grid"
        for i, row in enumerate(rows):
            cells = t.add_row().cells
            for j, v in enumerate(row):
                cells[j].text = ""
                run = cells[j].paragraphs[0].add_run(str(v))
                run.font.size = Pt(9.5)
                run.bold = i == 0 or row[0].startswith(("Settled", "Reserve"))
                if j > 0:
                    cells[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
                cells[j].width = Mm(widths[j])
        return t

    para("Statistical Office of the Republic of Slovenia\nRegister-based statistics unit", bold=True)
    para("To: Ministry of Finance, Budget Directorate, Division for transfers to local communities")
    para("Ref. 9611-204/2026-7          Ljubljana, 11 December 2026")
    para("Settlement statement of the count of occupied dwellings at 1 January 2026, housing equalization 2027",
         bold=True, size=13, after=8)
    para("Reserve class for the 2027 budget: Zahodna Slovenija class %d (amount due %s); Vzhodna Slovenija class %d "
         "(amount due %s)." % (Z["class"], eur(Z["due"]), V["class"], eur(V["due"])), bold=True, after=8)
    para("The statement is drawn up in the form of the Budget Directorate's circular of 14 July 2026 on everything "
         "posted to the registers or established by 30 November 2026. The dwellings added and removed are listed in "
         "the accompanying file, one row per dwelling with the item under which it is booked.")
    rows = [["Item", "Zahodna Slovenija", "Vzhodna Slovenija"],
            ["(a) Provisional count", fmt(Z["provisional"]), fmt(V["provisional"])],
            ["(b) Less: not lived in by anyone registered there on the reference date (verification)",
             "-" + fmt(Z["off"]), "-" + fmt(V["off"])],
            ["(c) Plus: newly occupied through postings after the provisional reading", "+" + fmt(Z["newly"]),
             "+" + fmt(V["newly"])],
            ["(c) Less: vacated through postings after the provisional reading", "-" + fmt(Z["vacated"]),
             "-" + fmt(V["vacated"])],
            ["(d) Plus: occupied dwellings in the stock that the dwelling register lacked", "+" + fmt(Z["lacked"]),
             "+" + fmt(V["lacked"])],
            ["(d) Less: occupied dwellings the register held that had left the stock", "-" + fmt(Z["left"]),
             "-" + fmt(V["left"])],
            ["Booked once, under stock (in (b) and in (d))", "+" + fmt(Z["both"]), "+" + fmt(V["both"])],
            ["Settled count", fmt(Z["settled"]), fmt(V["settled"])],
            ["Settled count times EUR 450", eur(450 * Z["settled"]), eur(450 * V["settled"])],
            ["Advances paid (94 per cent of the provisional count times EUR 450)",
             eur(450 * 0.94 * Z["provisional"]), eur(450 * 0.94 * V["provisional"])],
            ["Amount due on settlement", eur(Z["due"]), eur(V["due"])],
            ["Reserve class (EUR 250,000 steps)", str(Z["class"]), str(V["class"])]]
    grid(rows, [96, 35, 35])
    src("Dwellings. Amounts in EUR rounded to the euro; the amount due is worked out on the unrounded advances. "
        "Items as in section 4 of the circular; the dwellings behind each item are in the accompanying list.")
    para("Class %d covers an amount due from EUR %s up to EUR %s; class %d from EUR %s up to EUR %s." % (
        Z["class"], format(250000 * Z["class"], ","), format(250000 * (Z["class"] + 1), ","), V["class"],
        format(250000 * V["class"], ","), format(250000 * (V["class"] + 1), ",")))
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    para("1 Verification (item b)", bold=True, size=11.5)
    para("The Inspectorate's campaign of 2026 made %s visits in Zahodna Slovenija and %s in Vzhodna Slovenija and "
         "found no registered resident living in the dwelling at %s and %s of them. Each of these findings was read "
         "with the case files of the administrative units: the procedure and decision for every person registered "
         "in the dwelling at the provisional reading, the referral items on the person and the calls and statements "
         "in the visit log. A dwelling is taken off only where the records together show that every person "
         "registered there had stopped living there before 1 January 2026." % (
             fmt(Z["visited"]), fmt(V["visited"]), fmt(Z["found"]), fmt(V["found"])))
    rows = [["What the finding turned out to be", "Zahodna Slovenija", "Vzhodna Slovenija"],
            ["Every registered person gone before the reference date: taken off", fmt(Z["off"]), fmt(V["off"])],
            ["A registered person shown to have left on or after the reference date", fmt(Z["after"]),
             fmt(V["after"])],
            ["Nothing dated but the visit for a registered person", fmt(Z["visit_only"]), fmt(V["visit_only"])],
            ["The records disagree on the date", fmt(Z["disagree"]), fmt(V["disagree"])],
            ["Nobody registered there at the provisional reading", fmt(Z["struck_before"]), fmt(V["struck_before"])],
            ["A second order on a dwelling already found", fmt(Z["second_order"]), fmt(V["second_order"])],
            ["The person appeared in the procedure or the appeal was upheld", fmt(Z["appeared_appeal"]),
             fmt(V["appeared_appeal"])],
            ["Findings of the campaign", fmt(Z["found"]), fmt(V["found"])]]
    grid(rows, [96, 35, 35])
    src("Sources: Inspectorate's visit log of the 2026 campaign; administrative units' verification procedures and "
        "referral items; the Office's placement of 14 January 2026.")
    para("Of the dwellings taken off, %s in Zahodna Slovenija and %s in Vzhodna Slovenija were let to tourists as "
         "whole dwellings before the reference date and are booked once, under stock (item d)." % (
             fmt(Z["both"]), fmt(V["both"])))
    para("2 Postings after the provisional reading (item c)", bold=True, size=11.5)
    para("Registrations, deregistrations and deaths with an event date before 1 January 2026 that were posted "
         "after the reading of 12 January 2026 and by 30 November 2026, from the counters and electronic filings, "
         "the civil status batches and the foreigners' office batches, with reversed postings left out. Each "
         "arriving household is counted in the dwelling the registers together show it occupies: the dwelling "
         "number on its registration or on a later record, the only part at its address, or the only part at the "
         "address of which the consenting owner is the first-listed owner. A household the registers do not place "
         "is counted at its address and makes no dwelling newly occupied. A dwelling is vacated when every household "
         "counted in it at the reading had gone before the reference date and no arriving household is counted in "
         "it.")
    rows = [["", "Zahodna Slovenija", "Vzhodna Slovenija"],
            ["Dwellings newly occupied", fmt(Z["newly"]), fmt(V["newly"])],
            ["Dwellings vacated", fmt(Z["vacated"]), fmt(V["vacated"])],
            ["Net change", "%+d" % (Z["newly"] - Z["vacated"]), "%+d" % (V["newly"] - V["vacated"])]]
    grid(rows, [96, 35, 35])
    src("Sources: population register postings of 13 January to 30 November 2026; civil status batches; foreigners' "
        "office batches; cadastre building parts as read on 12 January 2026.")
    para("3 The housing stock (item d)", bold=True, size=11.5)
    para("The dwellings standing and in housing use on 1 January 2026 were set against the cadastre's building parts "
         "as read on 12 January 2026. The events to the stock were taken from the cadastre's change log, the "
         "construction completions returns for 2025, the municipal decisions on change of use and demolition, the "
         "register of accommodation establishments and the list of items outstanding in the annex of the 2025 "
         "settlement, each booked on the date on which it happened, with the records of one event taken once. "
         "Dwellings the register lacked are added where somebody with registered permanent residence was living "
         "in them on the reference date, including dwellings whose first household's registration was posted after "
         "the reading; dwellings the register still held that had left the stock are removed where they are in the "
         "provisional count.")
    rows = [["", "Zahodna Slovenija", "Vzhodna Slovenija"],
            ["Occupied dwellings the register lacked: added", fmt(Z["lacked"]), fmt(V["lacked"])],
            ["Occupied dwellings that had left the stock: removed", fmt(Z["left"]), fmt(V["left"])]]
    grid(rows, [96, 35, 35])
    src("Sources: cadastre change log; construction completions returns 2025; municipal decisions 2024 to 2026; "
        "register of accommodation establishments; annex of the 2025 settlement; addresses with registered persons "
        "and no dwelling part at the reading.")
    para("Prepared by: %s, register-based statistics unit, 11 December 2026" % analyst)
    para("Checked by: %s, 11 December 2026" % checker)
    para("Approved: Head of the register-based statistics unit")
    doc.core_properties.title = "Settlement statement, occupied dwellings at 1 January 2026"
    doc.save(path)
    postprocess.normalize_docx(path, analyst, checker, "2026-12-08T13:02:00Z", "2026-12-11T09:26:00Z", 14, 412, 77,
                               title="Settlement statement, occupied dwellings at 1 January 2026", company=SURS)
