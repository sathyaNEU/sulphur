#!/usr/bin/env python3
"""The golden workbook for ag_task12 architecture 9, from generator/figures.json, and golden.zip.

One workbook, as Coralhaven's Credit Portfolio Analytics team would hand it to the board: it opens on the bid call,
then a tab per FY2028 credit figure, the held-out checks, the range across defensible specifications, the record
reconciliation and the working notes. Cells hold values at full precision; formats round for display only."""
import json
import os
import shutil
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world  # noqa: E402
import postprocess  # noqa: E402
import sim  # noqa: E402

LOTS = sim.LOTS
NAVY = "1F3A5F"
HEAD = PatternFill("solid", fgColor="DCE6F0")
CALLFILL = PatternFill("solid", fgColor="EEF4E8")
THIN = Side(style="thin", color="9AA5B1")
BOLD = Font(name="Calibri", size=10, bold=True)
BODY = Font(name="Calibri", size=10)
TITLE = Font(name="Calibri", size=13, bold=True, color=NAVY)
SUB = Font(name="Calibri", size=9, italic=True, color="4A5568")


def lot_label(l):
    return "Lot %s" % l[1]


def words_list(items):
    items = list(items)
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c)
        cell.font = BOLD
        cell.fill = HEAD
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = Border(bottom=THIN)
    ws.row_dimensions[row].height = 30
    if widths:
        for j, wd in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + j)].width = wd


def put(ws, row, col, v, fmt=None, bold=False):
    c = ws.cell(row=row, column=col, value=v)
    c.font = BOLD if bold else BODY
    if fmt:
        c.number_format = fmt
    return c


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = SUB


def bid_call(wb, F):
    ws = wb.active
    ws.title = "Bid Call"
    title(ws, "Nordbrandt SME lots: FY2028 bid call",
          "Credit Portfolio Analytics for the board capital allocation round of 11 May 2027. Data room as at "
          "31 March 2027; FY2028 is 1 July 2027 to 30 June 2028; AUD.")
    bid = [lot_label(l) for l in F["call_bid"]]
    dec = [lot_label(l) for l in F["call_decline"]]
    call = "Bid for %s. Do not bid for %s: FY2028 expected credit loss exceeds the Schedule A contribution." % (
        words_list(bid), words_list(dec))
    ws["A4"] = call
    ws["A4"].font = Font(name="Calibri", size=11, bold=True)
    ws["A4"].fill = CALLFILL
    header(ws, 6, ["Lot", "Lot name", "State", "FY2028 PD (%)", "FY2028 LGD (%)", "FY2028 EAD (AUD M)",
                   "FY2028 ECL (AUD M)", "Schedule A contribution (AUD M)", "Headroom (AUD M)", "Call"],
           [7, 40, 7, 11, 11, 12, 12, 15, 12, 10])
    for k, l in enumerate(LOTS):
        r = 7 + k
        put(ws, r, 1, lot_label(l))
        put(ws, r, 2, sim.LOT_NAMES[l])
        put(ws, r, 3, sim.LOT_STATE[l])
        put(ws, r, 4, F["pd"]["golden"][l], "0.00")
        put(ws, r, 5, F["lgd"]["golden"][l], "0.0")
        put(ws, r, 6, F["ead"]["golden"][l], "#,##0.0")
        put(ws, r, 7, F["ecl"]["golden"][l], "0.000")
        put(ws, r, 8, F["c_lot"][l], "0.00")
        put(ws, r, 9, F["headroom"][l], "0.000;[Red]-0.000")
        put(ws, r, 10, "Bid" if l in F["call_bid"] else "No bid", bold=True)
    ws["A14"] = ("ECL is PD x LGD x EAD per term sheet clause 2.2, carried at full precision; cells hold unrounded "
                 "values and display rounded. Supporting tabs: PD FY2028, LGD FY2028, EAD FY2028.")
    ws["A14"].font = SUB
    thin = min(F["headroom"].items(), key=lambda kv: abs(kv[1]))
    ws["A15"] = "Closest lot to the line: %s, headroom AUD %.3fM against contribution AUD %.2fM." % (
        lot_label(thin[0]), thin[1], F["c_lot"][thin[0]])
    ws["A15"].font = SUB
    ws.freeze_panes = "A7"


def pd_tab(wb, F):
    ws = wb.create_sheet("PD FY2028")
    s1 = F["s1"]
    title(ws, "FY2028 probability of default by lot",
          "Logit on the FY2014 to FY2026 credit review panel; FX term built from signed net settlement flows "
          "less forward cover; FY2028 cover from forwards maturing after 30 June 2027.")
    header(ws, 4, ["Lot", "FY2028 PD (%)", "FY2026 forward cover (limit-weighted)",
                   "Cover still in force over FY2028", "No FX term (%)", "Unsigned FX turnover (%)",
                   "Panel default rate FY2014-FY2026 (%)"], [8, 12, 16, 16, 12, 14, 16])
    for k, l in enumerate(LOTS):
        r = 5 + k
        put(ws, r, 1, lot_label(l))
        put(ws, r, 2, F["pd"]["golden"][l], "0.00")
        put(ws, r, 3, s1["fy26_cover"][l], "0.0%")
        put(ws, r, 4, s1["fy28_cover_in_force"][l], "0.0%")
        put(ws, r, 5, F["pd"]["hurried"][l], "0.00")
        put(ws, r, 6, F["pd"]["unsigned"][l], "0.00")
        put(ws, r, 7, F["pd"]["direct"][l], "0.00")
    r = 13
    put(ws, r, 1, "Model terms", bold=True)
    header(ws, r + 1, ["Term", "Coefficient"])
    for k, (nm, v) in enumerate(s1["coef"].items()):
        put(ws, r + 2 + k, 1, nm)
        put(ws, r + 2 + k, 2, v, "0.0000")
    rr = r + 3 + len(s1["coef"])
    put(ws, rr, 1, "Schedule B FY2028 TWI log change against FY2027")
    put(ws, rr, 2, s1["twi_log_change_fy28"], "0.0000")
    ws.column_dimensions["A"].width = 44
    ws.freeze_panes = "A5"


def lgd_tab(wb, F):
    ws = wb.create_sheet("LGD FY2028")
    s2 = F["s2"]
    title(ws, "FY2028 loss given default by lot",
          "Sale price regressed on the latest and previous valuations across receiver disposals; current "
          "valuations unanchored, indexed to the FY2029 sale months, net of 3.5% plus AUD 15,000.")
    header(ws, 4, ["Lot", "FY2028 LGD (%)", "Indexed latest valuation, one haircut (%)",
                   "Realised LGD by property type (%)", "Latest valuation, no index (%)"], [8, 12, 18, 16, 16])
    for k, l in enumerate(LOTS):
        r = 5 + k
        put(ws, r, 1, lot_label(l))
        put(ws, r, 2, F["lgd"]["golden"][l], "0.0")
        put(ws, r, 3, F["lgd"]["rigorous"][l], "0.0")
        put(ws, r, 4, F["lgd"]["hurried"][l], "0.0")
        put(ws, r, 5, F["lgd"]["direct"][l], "0.0")
    rows = [("Receiver disposals used", s2["n_disposals"], "#,##0"),
            ("Sale over fresh value (phi)", s2["phi"], "0.0000"),
            ("Weight a revaluation puts on the fresh view", s2["w"], "0.000"),
            ("Ageing between last valuation and sale, per year", s2["ageing_per_year"], "0.0000"),
            ("Current facilities whose latest valuation follows an earlier one", s2["anchored_share_current"],
             "0.0%")]
    put(ws, 13, 1, "Disposal fit", bold=True)
    for k, (a, b, f) in enumerate(rows):
        put(ws, 14 + k, 1, a)
        put(ws, 14 + k, 2, b, f)
    ws.column_dimensions["A"].width = 52
    ws.freeze_panes = "A5"


def ead_tab(wb, F):
    ws = wb.create_sheet("EAD FY2028")
    s3 = F["s3"]
    title(ws, "FY2028 exposure at default by lot",
          "Drawdown share to default on defaulted revolvers, by connection and months of LedgerLink feed in the "
          "six months before default; no feed after completion (clause 3.5).")
    header(ws, 4, ["Lot", "FY2028 EAD (AUD M)", "Limit at cut-off (AUD M)", "Drawn at cut-off (AUD M)",
                   "LedgerLink connected share", "Lot drawdown history (AUD M)", "Pilot effect applied (AUD M)"],
           [8, 13, 13, 13, 13, 15, 15])
    for k, l in enumerate(LOTS):
        r = 5 + k
        p = F["lot_profile"][l]
        put(ws, r, 1, lot_label(l))
        put(ws, r, 2, F["ead"]["golden"][l], "#,##0.0")
        put(ws, r, 3, p["limit_aud_m"], "#,##0.0")
        put(ws, r, 4, p["drawn_aud_m"], "#,##0.0")
        put(ws, r, 5, p["connected_share"], "0.0%")
        put(ws, r, 6, F["ead"]["hurried"][l], "#,##0.0")
        put(ws, r, 7, F["ead"]["rigorous"][l], "#,##0.0")
    put(ws, 13, 1, "Drawdown regression", bold=True)
    header(ws, 14, ["Term", "Coefficient"])
    for k, (nm, v) in enumerate(s3["coef"].items()):
        put(ws, 15 + k, 1, nm)
        put(ws, 15 + k, 2, v, "0.0000")
    rr = 16 + len(s3["coef"])
    for k, (a, b, f) in enumerate([
            ("Connected defaults with the whole window in the Tallyo outage", s3["n_full_overlap"], "#,##0"),
            ("Outage less feed-on drawdown share, connected defaults", s3["delta_full_overlap"], "0.0000"),
            ("2024 pilot: withheld less control drawdown share", s3["pilot_effect"], "0.0000"),
            ("Defaults in the 2024 pilot arms", s3["n_pilot"], "#,##0")]):
        put(ws, rr + k, 1, a)
        put(ws, rr + k, 2, b, f)
    ws.column_dimensions["A"].width = 56
    ws.freeze_panes = "A5"


def checks_tab(wb, F):
    ws = wb.create_sheet("Held-out Checks")
    title(ws, "Held-out checks", "Each method refitted without the held-out records, then scored on them.")
    f1, f2, f3 = F["s1"]["falsification"], F["s2"]["falsification"], F["s3"]["falsification"]
    header(ws, 4, ["Check", "Method", "Error"], [58, 44, 12])
    rows = [("PD: exporter less importer default rate, FY2016 and FY2021 held out (pp)", "Signed net FX after cover",
             f1["golden"]),
            ("", "No FX term", f1["pooled"]), ("", "Division by TWI", f1["division"]),
            ("", "Unsigned FX turnover", f1["unsigned"]),
            ("LGD: disposals sold from July 2023, fit on sales before July 2022 (abs mean log error)",
             "Two-valuation regression", f2["golden"]),
            ("", "Indexed latest valuation, one haircut", f2["indexed_haircut"]),
            ("", "Indexed origination valuation", f2["origination_indexed"]),
            ("EAD: connected defaults inside the Tallyo outage, held out (drawdown share)",
             "Feed-months regression", f3["golden"]),
            ("", "History plus 2024 pilot effect", f3["pilot"]), ("", "Never-connected drawdown", f3["never_connected"]),
            ("", "Lot drawdown history", f3["history"])]
    for k, (a, b, v) in enumerate(rows):
        put(ws, 5 + k, 1, a)
        put(ws, 5 + k, 2, b)
        put(ws, 5 + k, 3, v, "0.0000")
    ws.freeze_panes = "A5"


def range_tab(wb, F):
    ws = wb.create_sheet("Specification Range")
    title(ws, "Range across defensible specifications",
          "Sample windows, link functions, functional forms and robust refits of each figure's chosen method.")
    header(ws, 4, ["Lot", "PD low (%)", "PD high (%)", "LGD low (%)", "LGD high (%)", "EAD low (AUD M)",
                   "EAD high (AUD M)", "ECL low (AUD M)", "ECL high (AUD M)", "Schedule A (AUD M)"],
           [8, 11, 11, 11, 11, 12, 12, 12, 12, 12])
    fam, cart = F["family"], F["cartesian"]
    for k, l in enumerate(LOTS):
        r = 5 + k
        put(ws, r, 1, lot_label(l))
        put(ws, r, 2, fam["pd"]["min"][l], "0.00")
        put(ws, r, 3, fam["pd"]["max"][l], "0.00")
        put(ws, r, 4, fam["lgd"]["min"][l], "0.0")
        put(ws, r, 5, fam["lgd"]["max"][l], "0.0")
        put(ws, r, 6, fam["ead"]["min"][l], "#,##0.0")
        put(ws, r, 7, fam["ead"]["max"][l], "#,##0.0")
        put(ws, r, 8, cart["ecl_min"][l], "0.000")
        put(ws, r, 9, cart["ecl_max"][l], "0.000")
        put(ws, r, 10, F["c_lot"][l], "0.00")
    ws["A12"] = "Combinations run: %s (PD %d x LGD %d x EAD %d); combinations changing the call: %d." % (
        format(cart["total"], ","), cart["n_variants"][0], cart["n_variants"][1], cart["n_variants"][2], cart["flips"])
    ws["A12"].font = SUB
    ws.freeze_panes = "A5"


def recon_tab(wb, F):
    ws = wb.create_sheet("Record Reconciliation")
    title(ws, "Data room records used", "Clause 4.1: repeated identifiers count once; voided, superseded, reversed, "
                                         "withdrawn and cancelled rows excluded.")
    header(ws, 4, ["File", "Rows", "Repeated ids", "Excluded on status", "Records used"], [50, 11, 13, 16, 13])
    for k, (f, c) in enumerate(sorted(F["counts"].items())):
        put(ws, 5 + k, 1, f)
        put(ws, 5 + k, 2, c["raw"], "#,##0")
        put(ws, 5 + k, 3, c["repeated_ids"], "#,##0")
        put(ws, 5 + k, 4, c["status_excluded"], "#,##0")
        put(ws, 5 + k, 5, c["kept"], "#,##0")
    ws.freeze_panes = "A5"


def notes_tab(wb, F):
    ws = wb.create_sheet("Notes")
    ws.column_dimensions["A"].width = 120
    lines = [
        "Working notes (R. Miller, Credit Portfolio Analytics)",
        "",
        "As-of. Data room cut-off 31 March 2027; internal bid term sheet CBF/ACQ/27-04 issued 16 April 2027. "
        "Cells carry full-precision values and display rounded.",
        "PD. Panel FY2014 to FY2026, one row per borrower-year, default as the panel records it. Logit on lot, "
        "division, log revenue, GDP growth, cash rate change and TWI log change, with each borrower's net FX share "
        "(exports less imports over annual revenue) times one less its forward cover, times the TWI change. "
        "FY2028 uses the tape revenue, FY2026 net FX shares (annualised FY2027 flows for borrowers onboarded in "
        "FY2027) and only the forwards that run past 30 June 2027; no new cover is written (clause 3.2).",
        "LGD. Receiver sales regressed on the last two valuations before default; revaluations carry part of the "
        "previous figure, so the latest valuation is unwound to a fresh view before indexing to the sale months "
        "July 2028 to June 2029 on the projected CRE index. Net proceeds less 3.5% and AUD 15,000; shortfall on limit.",
        "EAD. Drawdown share from twelve months before default, regressed on connection and the share of the six "
        "months before default with the feed delivered. The Tallyo outage cut the feed to every system; the 2024 "
        "pilot only withheld collections alerts. After completion no feed reaches anyone (clause 3.5).",
        "Excluded: deposit balances and the complaints register carry nothing on FY2028 credit loss.",
    ]
    for k, t in enumerate(lines):
        c = ws.cell(row=1 + k, column=1, value=t)
        c.font = BOLD if k == 0 else BODY
        c.alignment = Alignment(wrap_text=True, vertical="top")


def build(F, path):
    wb = Workbook()
    bid_call(wb, F)
    pd_tab(wb, F)
    lgd_tab(wb, F)
    ead_tab(wb, F)
    checks_tab(wb, F)
    range_tab(wb, F)
    recon_tab(wb, F)
    notes_tab(wb, F)
    wb.active = 0
    wb.save(path)
    created, modified, creator, last_by = world.CONTAINER_STAMPS[world.GOLDEN_XLSX]
    postprocess.normalize_ooxml(path, creator, last_by, created, modified,
                                title="Nordbrandt SME bid FY2028", excel=True, company=world.ORG)


def main():
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    gdir = os.path.join(world.TASK_DIR, "golden")
    if os.path.isdir(gdir):
        shutil.rmtree(gdir)
    os.makedirs(gdir)
    path = os.path.join(gdir, world.GOLDEN_XLSX)
    build(F, path)
    postprocess.own_mtimes(gdir, {})
    z = os.path.join(world.TASK_DIR, "golden.zip")
    postprocess.zip_folder(gdir, z, prefix="", zone="Australia/Sydney")
    print("golden workbook %s, golden.zip %s bytes" % (world.GOLDEN_XLSX, format(os.path.getsize(z), ",")))


if __name__ == "__main__":
    main()
