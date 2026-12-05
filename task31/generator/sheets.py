"""The Trust's two workbooks in target/ (the scheme office's candidate-site register for the gateways, and the
membership team's monthly membership and giving return) and the scheme map. Workbooks are written by openpyxl and
then passed through postprocess.normalize_ooxml by build.py; the map is drawn to the registers and saved with no
software chunk."""
import datetime as dt
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import docs as D  # noqa: E402
import render as R  # noqa: E402

FILES = {"gateways": "valley_gateways_candidate_sites.xlsx", "members": "membership_and_giving_2024_2026.xlsx",
         "map": "skelder_fells_valleys_map.png"}
ROAD_KM = {"Corvendale": 8.1, "Thrangill": 9.6, "Wythebeck": 6.4, "Stanraw": 10.2}
GW_GRID = {("Corvendale", "West"): "NY 2051 1462", ("Corvendale", "East"): "NY 2724 1180",
           ("Thrangill", "West"): "NY 2370 0590", ("Thrangill", "East"): "NY 3391 0995",
           ("Wythebeck", "West"): "SD 1872 9931", ("Wythebeck", "East"): "SD 2390 9644",
           ("Stanraw", "West"): "NY 4020 0381", ("Stanraw", "East"): "NY 5010 0010"}
LAND = {("Corvendale", "West"): "Trust freehold (former depot)", ("Corvendale", "East"): "Trust freehold",
        ("Thrangill", "West"): "lease offered by Thrangill Mill Estate", ("Thrangill", "East"): "County Council land",
        ("Wythebeck", "West"): "Trust freehold", ("Wythebeck", "East"): "agricultural tenancy, consent needed",
        ("Stanraw", "West"): "Trust freehold", ("Stanraw", "East"): "common land, Section 38 consent needed"}
HEAD = Font(name="Calibri", bold=True, size=11)
FILL = PatternFill("solid", fgColor="D9E1F2")


def gateways(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Candidate sites"
    head = ["gateway_ref", "valley", "end", "candidate_site", "grid_ref", "survey_site", "road_km_between_sites",
            "land_status", "pre_app_advice"]
    ws.append(head)
    refs = {"Corvendale": ("GW-C1", "GW-C2"), "Thrangill": ("GW-T1", "GW-T2"), "Wythebeck": ("GW-W1", "GW-W2"),
            "Stanraw": ("GW-S1", "GW-S2")}
    advice = ["received 2 Sep 2026", "requested", "received 19 Aug 2026", "received 2 Sep 2026", "not yet requested",
              "requested", "received 26 Aug 2026", "requested"]
    for i, (v, end, site) in enumerate(D.GATEWAYS):
        j = 0 if end == "West" else 1
        ws.append([refs[v][j], v, end, site, GW_GRID[(v, end)], "S" + R.SITES[v][j], ROAD_KM[v],
                   LAND[(v, end)], advice[i]])
    for c in ws[1]:
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(vertical="center")
    for col, w in zip("ABCDEFGHI", (12, 12, 7, 28, 14, 11, 21, 40, 20)):
        ws.column_dimensions[col].width = w
    for r in range(2, 10):
        ws.cell(row=r, column=7).number_format = "0.0"
    ws.freeze_panes = "A2"
    wb.save(path)


def members(path):
    rng = np.random.default_rng([core.SEED, 75])
    wb = Workbook()
    ws = wb.active
    ws.title = "Monthly"
    ws.append(["month", "new_members", "renewals", "lapsed", "members_month_end", "donations_gbp",
               "gift_aid_claimed_gbp", "legacies_gbp"])
    total = 18412
    m = dt.date(2024, 1, 1)
    while m <= dt.date(2026, 9, 1):
        summer = m.month in (5, 6, 7, 8, 9)
        new = int(rng.poisson(310 if summer else 190))
        lapsed = int(rng.poisson(205))
        renew = int(rng.poisson(1450 if m.month in (3, 4) else 1120))
        total = total + new - lapsed
        don = round(float(rng.gamma(9, 2100 if summer else 1600)), 2)
        ga = round(don * float(rng.uniform(0.11, 0.19)), 2)
        leg = round(float(rng.choice([0.0, 0.0, 0.0, rng.gamma(2, 9000)])), 2)
        ws.append([m.strftime("%Y-%m"), new, renew, lapsed, total, don, ga, leg])
        m = (m.replace(day=28) + dt.timedelta(days=5)).replace(day=1)
    for c in ws[1]:
        c.font, c.fill = HEAD, FILL
    for col, w in zip("ABCDEFGH", (10, 13, 10, 9, 19, 15, 21, 14)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row[5:8]:
            c.number_format = "#,##0.00"
        row[4].number_format = "#,##0"
    ws.freeze_panes = "A2"
    wb.save(path)


def scheme_map(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9.0, 6.4), dpi=110)
    ax.set_facecolor("#F3F1E8")
    roads = {"Corvendale": ((0.8, 8.3), (5.4, 7.5)), "Thrangill": ((3.8, 5.3), (9.8, 6.1)),
             "Wythebeck": ((0.6, 3.1), (4.2, 1.9)), "Stanraw": ((5.6, 2.9), (9.8, 1.5))}
    rng = np.random.default_rng([core.SEED, 76])
    for v, (a, b) in roads.items():
        xs = np.linspace(a[0], b[0], 40)
        ys = np.linspace(a[1], b[1], 40) + 0.18 * np.sin(np.linspace(0, 3.1, 40) * 2)
        ax.plot(xs, ys, color="#8C6D46", lw=2.2, zorder=2)
        ax.fill_between(xs, ys - 0.55, ys + 0.55, color="#DDE8D2", zorder=1)
        ax.text(a[0] - 0.1, a[1] + 0.75, v, ha="left", fontsize=11, style="italic", color="#3B4A2F")
        for end, (x, y), site in (("West", a, R.SITES[v][0]), ("East", b, R.SITES[v][1])):
            ax.plot(x, y, marker="s", color="#B03A2E", ms=9, zorder=4)
            name = next(g[2] for g in D.GATEWAYS if g[0] == v and g[1] == end)
            ax.text(x, y - 0.42, "%s\n(survey site %s)" % (name, site), ha="center", va="top", fontsize=6.6)
        parks = R.PARKS[v]
        for k, p in enumerate(parks):
            f = (k + 1) / (len(parks) + 1)
            x = a[0] + f * (b[0] - a[0]) + rng.normal(0, 0.08)
            y = a[1] + f * (b[1] - a[1]) + 0.18 * np.sin(f * 3.1 * 2) + rng.choice([-0.32, 0.32])
            ax.plot(x, y, marker="o", color="#1F4E79", ms=4.5, zorder=4)
            ax.text(x, y + 0.12, p[0], ha="center", fontsize=5.6, color="#1F4E79")
    ax.plot([], [], "s", color="#B03A2E", label="candidate gateway and road survey site")
    ax.plot([], [], "o", color="#1F4E79", label="honeypot car park (register code)")
    ax.legend(loc="lower left", fontsize=7, frameon=False)
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 9.4)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(R.ORG + ": Valley Gateways scheme, 2027 (schematic, not to scale)", fontsize=10)
    fig.savefig(path, metadata={"Software": None}, facecolor="white")
    plt.close(fig)


def write_all(out):
    gateways(os.path.join(out, FILES["gateways"]))
    members(os.path.join(out, FILES["members"]))
    scheme_map(os.path.join(out, FILES["map"]))
