#!/usr/bin/env python3
"""ag_task15/generator/pack.py -- Stage 3 input pack, metadata, figures.json, and effort.json builder.

Builds all 11 usable files across 6 extensions / 5 categories (.docx, .txt, .tsv, .csv, .json, .ndjson)
under ag_task15/target/ directly from core.build_bramley_enterprise(PRIMARY_SEED, collect_episodes=True),
scrubs OOXML metadata through postprocess.normalize_docx, sets distinct pre-as-of timestamps, cuts
ag_task15/target.zip deterministically via postprocess.zip_folder, and writes metadata.json,
generator/figures.json, and generator/effort.json from the exact same computed objects.
"""
import csv
import datetime
import json
import math
import os
import random
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import postprocess  # noqa: E402
from docx import Document  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402

AS_OF_DATE = "2026-10-31"
TARGET_DIR = os.path.join(TASK_DIR, "target")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
META_PATH = os.path.join(TASK_DIR, "metadata.json")
FIGURES_PATH = os.path.join(HERE, "figures.json")
EFFORT_PATH = os.path.join(HERE, "effort.json")

MONTH_LABELS = [
    "2024-05", "2024-06", "2024-07", "2024-08", "2024-09", "2024-10",
    "2024-11", "2024-12", "2025-01", "2025-02", "2025-03", "2025-04",
    "2025-05", "2025-06", "2025-07", "2025-08", "2025-09", "2025-10",
    "2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
    "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10",
]

WD_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

# Distinct realistic UK corporate name generators (>4 distinct name shapes, zero collisions with persona names)
UK_PREFIXES = [
    "Albion", "Avon", "Bayswater", "Pennine", "Severn", "Clyde", "Forth", "Tyne", "Derwent", "Ouse",
    "Mersey", "Wye", "Medway", "Chiltern", "Cotswold", "Malvern", "Peak", "Solent", "Humber", "Tamar",
    "Calder", "Wharfe", "Ribble", "Tees", "Wear", "Lune", "Nene", "Stour", "Kennet", "Waveney",
    "Crompton", "Hartwell", "Brampton", "Langley", "Alderney", "Kestrel", "Peregrine", "Osprey", "Gannet", "Curlew",
    "Whitmore", "Ashford", "Birkdale", "Chiswick", "Dunstable", "Evesham", "Farnham", "Grantham", "Hexham", "Ilkley",
    "Kendal", "Lichfield", "Marlow", "Newbury", "Otley", "Penrith", "Romsey", "Stamford", "Tavistock", "Uppingham",
    "Verulam", "Wimborne", "Yarm", "Bracken", "Thistle", "Rowan", "Hawthorn", "Linden", "Sycamore", "Juniper",
]
UK_MID_BY_VERT = {
    0: ["Capital", "Advisory", "Legal", "Fiduciary", "Chambers", "Actuarial", "Payments", "Clearing", "Treasury"],
    1: ["Engineering", "Structures", "Geotechnics", "Robotics", "Controls", "Systems", "Photonics", "Acoustics", "Rail"],
    2: ["Studios", "Editorial", "Creative", "Interactive", "Design", "Productions", "Publishing", "Sound", "Visuals"],
    3: ["Diagnostics", "Biosciences", "Therapeutics", "MedTech", "Clinical", "Genomics", "Health", "Pharma", "Labs"],
    4: ["Logistics", "Facilities", "Workforce", "Procurement", "Compliance", "Property", "Advisory", "Services", "Group"],
}
UK_SUFFIXES = ["Ltd", "LLP", "PLC", "Partners", "UK Ltd", "Consulting Ltd", "Associates", "Holdings"]

SURVEYOR_BY_HUB = {
    "BRI_HAR": ("RICS-SW-184", "RICS-SW-196"),
    "LEE_AIR": ("RICS-YK-317", "RICS-YK-329"),
    "MAN_DEA": ("RICS-NW-412", "RICS-NW-425"),
    "EDI_NEW": ("RICS-SC-209", "RICS-SC-221"),
    "BIR_COL": ("RICS-WM-508", "RICS-WM-519"),
    "GLA_BLY": ("RICS-SC-235", "RICS-SC-247"),
    "CAR_CEN": ("RICS-WL-149", "RICS-WL-162"),
    "NOT_LAC": ("RICS-EM-541", "RICS-EM-553"),
    "NEW_QUA": ("RICS-NE-271", "RICS-NE-284"),
    "SHE_KEL": ("RICS-YK-342", "RICS-YK-355"),
    "LIV_DOC": ("RICS-NW-438", "RICS-NW-449"),
    "YOR_STA": ("RICS-YK-317", "RICS-YK-361"),
    "EXE_QUA": ("RICS-SW-219", "RICS-SW-228"),
    "BAT_ABB": ("RICS-SW-184", "RICS-SW-203"),
    "CAM_MIL": ("RICS-EE-604", "RICS-EE-617"),
    "REA_THA": ("RICS-SE-623", "RICS-SE-636"),
}
ACCOUNT_MANAGERS = [
    "AM-BR04", "AM-LD11", "AM-MN08", "AM-ED03", "AM-BM07", "AM-GL02", "AM-CF05", "AM-NT09",
    "AM-NC06", "AM-SH12", "AM-LV14", "AM-YK10", "AM-EX15", "AM-CM13", "AM-RD16",
]
CRM_TAGS = ["QBR_COMPLETE", "MULTI_SITE_INTEREST", "ANNUAL_CHECKIN", "EXPANSION_WATCH", "RENEWAL_PREP", "PORTAL_ACTIVE"]

LANDLORD_INFO = {
    "BRI_HAR": ("Harbourside Commercial Estates LLP", 34.50, 9.80, 412000, 44800, 9, True, "2032-03-31"),
    "LEE_AIR": ("Aire Valley Property Trust", 31.25, 8.95, 368000, 42240, 6, True, "2031-09-30"),
    "MAN_DEA": ("Deansgate Institutional Holdings Ltd", 36.80, 10.40, 485000, 49920, 9, True, "2033-06-30"),
    "EDI_NEW": ("Forth Heritage Properties Ltd", 35.10, 9.50, 394000, 33280, 6, False, "2030-12-31"),
    "BIR_COL": ("Colmore Row Real Estate PLC", 33.40, 9.60, 438000, 46080, 9, True, "2032-09-30"),
    "GLA_BLY": ("Blythswood Square Investments Ltd", 30.80, 8.75, 342000, 36480, 6, True, "2031-03-31"),
    "CAR_CEN": ("Taff Central Office Fund LLP", 28.90, 8.20, 298000, 38400, 6, True, "2031-12-31"),
    "NOT_LAC": ("Lace Market Heritage Estates Ltd", 27.60, 8.10, 286000, 39680, 6, False, "2030-06-30"),
    "NEW_QUA": ("Tyne Quayside Workspace Holdings", 27.10, 7.90, 274000, 37120, 6, True, "2031-06-30"),
    "SHE_KEL": ("Kelham Island Commercial Partners", 26.40, 7.80, 261000, 35840, 6, True, "2032-03-31"),
    "LIV_DOC": ("Mersey Waterfront Properties PLC", 28.50, 8.35, 305000, 38400, 6, True, "2031-09-30"),
    "YOR_STA": ("Ousegate Office Developments Ltd", 29.40, 8.40, 279000, 30720, 6, False, "2030-09-30"),
    "EXE_QUA": ("Devon Quay Commercial Trust", 28.20, 8.05, 254000, 29760, 6, True, "2031-03-31"),
    "BAT_ABB": ("Somerset Georgian Estates LLP", 32.60, 9.10, 312000, 26880, 6, False, "2030-12-31"),
    "CAM_MIL": ("Cambridgeshire Science & Office PLC", 39.20, 10.65, 462000, 43520, 9, True, "2033-03-31"),
    "REA_THA": ("Thames Valley Institutional REIT", 37.90, 10.20, 449000, 42240, 9, True, "2032-12-31"),
}

# Standard UK Bank Holidays across May 2024 - Oct 2026 (plus Scottish dates for EDI/GLA)
UK_BANK_HOLIDAYS = {
    datetime.date(2024, 5, 6),
    datetime.date(2024, 5, 27),
    datetime.date(2024, 8, 26),
    datetime.date(2024, 12, 25),
    datetime.date(2024, 12, 26),
    datetime.date(2025, 1, 1),
    datetime.date(2025, 4, 18),
    datetime.date(2025, 4, 21),
    datetime.date(2025, 5, 5),
    datetime.date(2025, 5, 26),
    datetime.date(2025, 8, 25),
    datetime.date(2025, 12, 25),
    datetime.date(2025, 12, 26),
    datetime.date(2026, 1, 1),
    datetime.date(2026, 4, 3),
    datetime.date(2026, 4, 6),
    datetime.date(2026, 5, 4),
    datetime.date(2026, 5, 25),
    datetime.date(2026, 8, 31),
}
SCOT_EXTRA_HOLIDAYS = {
    datetime.date(2024, 8, 5),
    datetime.date(2024, 12, 2),
    datetime.date(2025, 1, 2),
    datetime.date(2025, 8, 4),
    datetime.date(2025, 12, 1),  # St Andrew's Day observed
    datetime.date(2026, 1, 2),
    datetime.date(2026, 8, 3),
}


def _ensure_workday(dt_val, hub_id=None, step=-1, max_date=datetime.date(2026, 10, 30)):
    excl = set(UK_BANK_HOLIDAYS)
    if hub_id in ("EDI_NEW", "GLA_BLY"):
        excl |= SCOT_EXTRA_HOLIDAYS
    d = min(dt_val, max_date)
    while d.weekday() >= 5 or d in excl:
        d += datetime.timedelta(days=step)
    return d


def _build_hub_workday_calendar(hub_id, n_days, rng):
    """Return a list of n_days real UK Mon-Fri dates in 2025-11-01..2026-10-31 such that:
      - Every UK bank holiday (and Scottish holiday for EDI/GLA) is excluded.
      - date[d_idx].weekday() == d_idx % 5 identically for every d_idx in 0..n_days-1.
      - Dates progress smoothly across the 12 months Nov 2025 - Oct 2026 matching core.py's mo12.
    """
    start = datetime.date(2025, 11, 1)
    end = datetime.date(2026, 10, 31)
    excl = set(UK_BANK_HOLIDAYS)
    if hub_id in ("EDI_NEW", "GLA_BLY"):
        excl |= SCOT_EXTRA_HOLIDAYS

    by_wd = {w: [] for w in range(5)}
    cur = start
    while cur <= end:
        if cur.weekday() < 5 and cur not in excl:
            by_wd[cur.weekday()].append(cur)
        cur += datetime.timedelta(days=1)

    # Required count of each weekday for d_idx = 0..n_days-1 where wd = d_idx % 5
    need = {w: (n_days // 5) + (1 if w < (n_days % 5) else 0) for w in range(5)}
    chosen_by_wd = {}
    for w in range(5):
        pool = list(by_wd[w])
        if len(pool) < need[w]:
            # Re-add a non-Christmas excluded day only if strictly needed (never happens for 246..251)
            extra = [d for d in sorted(excl) if d.weekday() == w and d.month != 12 and start <= d <= end]
            pool = sorted(pool + extra)
        drop_n = len(pool) - need[w]
        if drop_n > 0:
            # Drop hub-specific scheduled deep-clean / facilities closure days spread across the year
            drop_idxs = sorted(rng.sample(range(2, len(pool) - 2), drop_n))
            pool = [d for i, d in enumerate(pool) if i not in drop_idxs]
        chosen_by_wd[w] = sorted(pool)

    # Map d_idx -> chosen_by_wd[d_idx % 5][d_idx // 5]
    cal = [chosen_by_wd[d_idx % 5][d_idx // 5] for d_idx in range(n_days)]
    for d_idx, dt_val in enumerate(cal):
        assert dt_val.weekday() == (d_idx % 5), f"Weekday mismatch at {hub_id} {d_idx}"
    return cal


def _fmt_hhmmss(hours_after_8am):
    total_sec = int(round(hours_after_8am * 3600.0))
    total_sec = max(0, min(36000, total_sec))
    hh = 8 + (total_sec // 3600)
    rem = total_sec % 3600
    mm = rem // 60
    ss = rem % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def _build_org_identity_maps(orgs):
    """Map core org_ids to realistic non-constant-step UK CRM account IDs and diverse UK company names."""
    rng_id = random.Random(2026103101)
    id_map = {}
    name_map = {}
    contract_id_map = {}
    used_names = set()
    cur_code = 20411
    cur_ctr = 71040

    # Shuffle iteration order so org codes and company names are non-alphabetical and non-constant step
    idxs = list(range(len(orgs)))
    rng_id.shuffle(idxs)
    for pos, idx in enumerate(idxs):
        o = orgs[idx]
        cur_code += rng_id.randint(3, 19)
        cur_ctr += rng_id.randint(5, 29)
        ext_id = f"BF-{cur_code:05d}"
        id_map[o["org_id"]] = ext_id
        contract_id_map[o["org_id"]] = f"CTR-{cur_ctr:06d}"

        vert = o["vert"]
        mids = UK_MID_BY_VERT[vert]
        for attempt in range(40):
            shape_kind = (pos + attempt) % 4
            p1 = rng_id.choice(UK_PREFIXES)
            p2 = rng_id.choice(UK_PREFIXES)
            mid = rng_id.choice(mids)
            suf = rng_id.choice(UK_SUFFIXES)
            if shape_kind == 0:
                cname = f"{p1} {mid} {suf}"
            elif shape_kind == 1 and p1 != p2:
                cname = f"{p1} & {p2} {suf}"
            elif shape_kind == 2:
                cname = f"{p1} {mid}"
            else:
                cname = f"North {p1} {mid} {suf}" if (pos % 2 == 0) else f"{p1} Valley {mid} {suf}"
            if cname not in used_names:
                used_names.add(cname)
                name_map[o["org_id"]] = cname
                break
        else:
            cname = f"{UK_PREFIXES[pos % len(UK_PREFIXES)]} {mids[0]} {cur_code} Ltd"
            used_names.add(cname)
            name_map[o["org_id"]] = cname
    return id_map, name_map, contract_id_map


def _write_capex_memo_docx(out_path):
    """Write bramley_flexplus_capex_memo_oct2026.docx pinning strictly business WHAT definitions (zero HOW hints)."""
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)
    style.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)

    # Header block
    h_p = doc.add_paragraph()
    r = h_p.add_run("BRAMLEY FLEX LTD  |  COMMERCIAL FINANCE MEMORANDUM")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x0F, 0x3D, 0x5E)

    meta_lines = [
        ("To:", "Capital Investment Committee, Bramley Flex Ltd"),
        ("From:", "Imogen Aldridge, VP Commercial Finance (Bristol)"),
        ("Date:", "26 October 2026 (Commercial Planning Cut-Off: 31 October 2026)"),
        ("Subject:", "FY2027-FY2028 Nationwide Flex-Plus Subscription and Drop-In Pod Rollout Payback Basis"),
    ]
    tbl_hdr = doc.add_table(rows=len(meta_lines), cols=2)
    tbl_hdr.autofit = False
    for r_i, (lbl, val) in enumerate(meta_lines):
        c0, c1 = tbl_hdr.rows[r_i].cells
        c0.width = Inches(1.1)
        c1.width = Inches(5.3)
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(lbl)
        r0.bold = True
        c1.paragraphs[0].add_run(val)

    doc.add_paragraph("")

    # Section 1
    s1 = doc.add_paragraph()
    r1 = s1.add_run("1. Purpose and Planning Window")
    r1.bold = True
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = RGBColor(0x0F, 0x3D, 0x5E)
    doc.add_paragraph(
        "The Capital Investment Committee is reviewing the nationwide rollout of Bramley Flex's Flex-Plus "
        "corporate workspace subscription tier alongside metered drop-in collaboration pod access across all "
        "16 UK hubs. Operating records for this review close as of 31 October 2026. The evaluation window "
        "spans eight fiscal quarters from Q1 FY2027 (commencing 1 January 2027) through Q4 FY2028 (ending "
        "31 December 2028), all figures stated in GBP excluding UK VAT."
    )

    # Section 2
    s2 = doc.add_paragraph()
    r2 = s2.add_run("2. Upfront Capital Outlay and Payback Quarter Definition")
    r2.bold = True
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = RGBColor(0x0F, 0x3D, 0x5E)
    doc.add_paragraph(
        "Total upfront buildout and launch capital committed at programme approval is GBP 1,645,000, comprising "
        "three fixed enterprise workstreams:"
    )

    cap_rows = [
        ("Enterprise Capital Workstream", "Scope Basis", "Upfront Outlay (GBP)"),
        ("Hub Suite & Floorplate Refit", "16 UK hubs per hub lease schedule", "1,109,000"),
        ("Drop-In Pod Access Hardware", "64 collaboration pods at GBP 6,500 per pod", "416,000"),
        ("Billing & Member Portal Launch", "Centralized metering and corporate invoicing upgrade", "120,000"),
        ("Total Enterprise Upfront Capital Outlay", "Single nationwide capital envelope", "1,645,000"),
    ]
    tbl_cap = doc.add_table(rows=len(cap_rows), cols=3)
    for r_i, row_vals in enumerate(cap_rows):
        for c_i, val in enumerate(row_vals):
            p = tbl_cap.rows[r_i].cells[c_i].paragraphs[0]
            run = p.add_run(val)
            if r_i in (0, len(cap_rows) - 1):
                run.bold = True

    doc.add_paragraph(
        "Under Committee capital policy, the programme payback quarter is defined as the first fiscal quarter "
        "within Q1 FY2027 through Q4 FY2028 in which undiscounted cumulative net incremental enterprise cash flow "
        "equals or exceeds the GBP 1,645,000 upfront buildout outlay. If cumulative net incremental cash flow "
        "remains below GBP 1,645,000 through Q4 FY2028, payback is classified as Beyond FY2028. Quarterly net "
        "incremental enterprise cash flow equals incremental Flex-Plus corporate subscription revenue, less "
        "incremental physical floorplate lease commitments charged to the programme, plus net incremental "
        "contribution from metered drop-in collaboration pods."
    )

    # Section 3
    s3 = doc.add_paragraph()
    r3 = s3.add_run("3. Corporate Subscription Scope, Renewal Phasing, and Physical Lease Charges")
    r3.bold = True
    r3.font.size = Pt(11.5)
    r3.font.color.rgb = RGBColor(0x0F, 0x3D, 0x5E)
    doc.add_paragraph(
        "The addressable nationwide rollout population consists exclusively of scheduled FY2027-FY2028 renewing "
        "corporate accounts that were active throughout the 2024-2026 review period and were not already enrolled "
        "in the 2024-2026 Flex-Plus pilot. Multi-year anchor tenants on locked post-2028 leases, prior exited "
        "accounts, and recent post-2024 new signups are outside the pilot comparison cohort and outside the "
        "FY2027-FY2028 renewal wave. Each scheduled renewing account converts at the start of its contractual "
        "renewal quarter at a budgeted 85.0% expected Flex-Plus adoption share."
    )
    doc.add_paragraph(
        "Incremental Flex-Plus subscription revenue is evaluated on a monthly net revenue per baseline contracted "
        "seat basis (capturing tier pricing uplift together with incremental seat expansion revenue on adopting "
        "accounts), recognized across all three months of each adopting account's renewal quarter and every "
        "subsequent quarter through Q4 FY2028. For physical capacity budgeting, once a renewing cohort adopts "
        "Flex-Plus, the programme P&L absorbs two recurring monthly landlord lease charges at each hub's monthly "
        "landlord cost per physical desk from the renewal quarter onward: first, the unbilled physical floorplate "
        "desk overhead (physical desks allocated minus contracted billed seats) carried on the adopting cohort's "
        "reallocated Flex-Plus suites; and second, the physical floorplate desk cost of incremental expansion "
        "seats added by Flex-Plus adoption (sized using the estimated 12-month Flex-Plus seat expansion rate "
        "applied to adopting baseline seats at each renewal cohort's effective physical lease cost per billed "
        "seat)."
    )

    # Section 4
    s4 = doc.add_paragraph()
    r4 = s4.add_run("4. Metered Drop-In Collaboration Pod Economics and Launch Waves")
    r4.bold = True
    r4.font.size = Pt(11.5)
    r4.font.color.rgb = RGBColor(0x0F, 0x3D, 0x5E)
    doc.add_paragraph(
        "Following badge-reader installation across all 64 collaboration pods, each distinct individual drop-in "
        "pod visit is budgeted to generate GBP 8.40 in net incremental contribution (ex-VAT, net of variable "
        "turnover cleaning and support consumables). Metered pod cash contribution is phased on an equal-quarterly "
        "run-rate basis (one quarter of annualized drop-in visits per hub per active quarter), launching at the "
        "start of Q1 FY2027 for Wave-1 hubs (launch wave 0 in the hub lease schedule) and at the start of "
        "Q2 FY2027 for Wave-2 hubs (launch wave 1). No additional fixed head-office operating expenses or "
        "working-capital timing lags are assumed beyond the GBP 1,645,000 upfront outlay."
    )

    doc.save(out_path)
    postprocess.normalize_docx(
        out_path,
        creator="Imogen Aldridge",
        last_by="Imogen Aldridge",
        created="2026-10-24T10:14:00Z",
        modified="2026-10-26T16:42:00Z",
        revision=3,
        total_time=47,
        seed="ag15-v5-memo",
        title="FY2027-FY2028 Flex-Plus Capital Payback Basis",
        company="Bramley Flex Ltd",
    )


def _write_ops_notes_txt(out_path):
    """Write estates_and_telemetry_notes.txt: purely factual operating context with zero method cues."""
    text = """BRAMLEY FLEX LTD - ESTATES & WORKPLACE OPERATIONS BRIEFING NOTES
Compiled by: Callum MacLeod (Head of Estates and Floorplate Planning, Edinburgh)
             Owain Maddocks (Head of Hub Workplace Operations, Cardiff)
Date: 28 October 2026

1. Floorplate Partitioning and Surveyor Audits
Across our 16 UK hubs, commercial leases are structured around each building's structural column and HVAC
bay grid (recorded in the hub lease register as structural bay area and target desk planning density).
Private enclosed team suites are demised along full structural acoustic wall lines, whereas open-plan
coworking flex desks share common floorplate zones without individual suite walls. Regional RICS
surveyors carry out monthly physical desk counts across occupied tenant floorplates and record separate
dilapidation or refit void desks whenever suites turn over or undergo minor wall works. A handful of
hub-months lack a completed audit sheet where surveyor visits slipped past month-end, and minor
adjoining-partition works create modest month-to-month variance in counted desks.

2. Corporate Account Telemetry and Pilot Operations
During 2024-2026, Phoebe Hargreaves's enterprise pricing group ran an opt-in Flex-Plus corporate pilot
across flex-eligible accounts (excluding long-term locked anchor leases, prior exited accounts, and
recent post-2024 signups). Standard monthly CRM and workplace operations extracts track each active
corporate account's contracted seats, passing seat rate (subject to annual anniversary CPI uplift),
tenure, sector, pre-pilot trailing seat growth, monthly Tuesday-Thursday badge attendance rate,
meeting-room overage billings, account pulse ratings, and monthly net subscription revenue per baseline
seat. Flex-Plus accounts receive bundled meeting-room allowances and flexible mid-week access rights as
part of the tier package. Regional CRM entries occasionally carry minor spacing or casing drift from
local hub administration.

3. Drop-In Collaboration Pod Operating Hours and Ceiling Occupancy Sensors
All 16 hubs operate standard business hours from 08:00 to 18:00 (10.0 hours per open workday), Monday
through Friday, closing on statutory UK bank holidays (with Scottish bank holidays observed in Edinburgh
and Glasgow) plus occasional scheduled deep-clean maintenance closures. Each hub houses between three and
five six-seat shared drop-in collaboration pods. To comply with UK GDPR workplace privacy rules, no
cameras, door-turnstile counters, or individual badge swipes are currently fitted on drop-in pods; each
pod carries a single ceiling-mounted passive infrared occupancy sensor. The sensor opens an occupied
interval when motion is first detected in an empty pod and closes the interval only once the pod returns
to completely empty, logging a single contiguous occupied timestamp span whenever one or more members
use the pod at the same time. Periodic firmware updates and sensor recalibrations take individual pod
sensors offline on occasional scheduled hub workdays; annualized pod demand for FY2027-FY2028 planning
reflects each hub's full scheduled open workday calendar, adjusted for historical sensor maintenance
outages.
"""
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _write_distractors(target_dir):
    """Build 3 unlabelled domain-authentic distractors across .json, .ndjson, and .tsv."""
    rng_d = random.Random(2026103199)

    # Distractor 1: hub_espresso_roaster_orders_2026.json (strictly Mon-Fri non-bank-holiday deliveries)
    roasters = ["Clifton Coffee Roasters", "North Star Leeds", "Cairngorm Roastery", "Coaltown Ammanford", "Monmouth Wholesale"]
    bean_blends = ["House Espresso Blend", "Single-Origin Decaf", "Filter Seasonal Lot", "Oat Barista Crate"]
    orders = []
    ord_num = 4108
    for hi, h in enumerate(core.HUB_SCHEDULE):
        n_ord = rng_d.randint(14, 21)
        for k in range(n_ord):
            ord_num += rng_d.randint(2, 11)
            day_off = rng_d.randint(0, 295)
            d_dt = datetime.date(2026, 1, 5) + datetime.timedelta(days=day_off)
            if d_dt > datetime.date(2026, 10, 29):
                d_dt = datetime.date(2026, 10, 20) - datetime.timedelta(days=rng_d.randint(0, 12))
            d_dt = _ensure_workday(d_dt, h["hub_id"], step=-1, max_date=datetime.date(2026, 10, 29))
            kg = round(rng_d.uniform(18.0, 64.0), 1)
            unit_p = round(rng_d.uniform(16.4, 22.8), 2)
            orders.append({
                "po_reference": f"CAF-{ord_num:05d}",
                "hub_id": h["hub_id"],
                "delivery_date": d_dt.isoformat(),
                "supplier": roasters[(hi + k) % len(roasters)],
                "product_line": rng_d.choice(bean_blends),
                "quantity_kg_or_cases": kg,
                "unit_cost_gbp": unit_p,
                "invoice_total_gbp": round(kg * unit_p, 2),
            })
    orders.sort(key=lambda r: (r["delivery_date"], r["po_reference"]))
    with open(os.path.join(target_dir, "hub_espresso_roaster_orders_2026.json"), "w", encoding="utf-8") as f:
        json.dump({"fiscal_year": "FY2026_YTD", "as_of": "2026-10-29", "orders": orders}, f, indent=2)

    # Distractor 2: member_networking_events_2026.ndjson (Mon-Fri workdays, season-consistent titles)
    event_topics = [
        "Founder Breakfast Roundtable", "Regional Seed Pitch Clinic", "Sustainability in Operations",
        "Product Design Critique Evening", "UK Tax & R&D Relief Briefing", "Hybrid Team Leadership Coffee",
        "Local Engineering Lightning Talks", "SEASONAL_SOCIAL",
    ]
    evt_id = 9031
    lines = []
    for hi, h in enumerate(core.HUB_SCHEDULE):
        n_ev = rng_d.randint(9, 15)
        for _ in range(n_ev):
            evt_id += rng_d.randint(3, 14)
            d_dt = datetime.date(2026, 1, 14) + datetime.timedelta(days=rng_d.randint(0, 282))
            d_dt = _ensure_workday(d_dt, h["hub_id"], step=-1, max_date=datetime.date(2026, 10, 27))
            topic = rng_d.choice(event_topics)
            if topic == "SEASONAL_SOCIAL":
                if d_dt.month <= 2:
                    topic = "Winter Member Social"
                elif d_dt.month <= 5:
                    topic = "Spring Member Social"
                elif d_dt.month <= 8:
                    topic = "Summer Member Social"
                else:
                    topic = "Autumn Member Social"
            rsvp = rng_d.randint(18, 74)
            att = max(9, int(round(rsvp * rng_d.uniform(0.58, 0.91))))
            lines.append(json.dumps({
                "event_code": f"EVT-{evt_id:05d}",
                "hub_id": h["hub_id"],
                "event_date": d_dt.isoformat(),
                "title": topic,
                "registered_members": rsvp,
                "checked_in_members": att,
                "catering_spend_gbp": round(att * rng_d.uniform(6.5, 14.2), 2),
                "host_partner": "Community Team" if rng_d.random() < 0.65 else "External Sponsor",
            }))
    with open(os.path.join(target_dir, "member_networking_events_2026.ndjson"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    # Distractor 3: art_wall_gallery_rotations_2026.tsv (Mon-Fri workdays)
    artists = [
        "Eleanor Sutcliffe", "Declan Gallagher", "Niamh Pritchard", "Tariq Al-Mansoor",
        "Freya Lindholm", "Gareth Pritchard", "Meera Subramanian", "Rowan McAllister",
        "Ailsa Hendry", "Kieran Doyle",
    ]
    media = ["Screenprint Series", "Oil on Linen", "Architectural Photography", "Ceramic Relief", "Woodcut Edition"]
    rot_id = 307
    with open(os.path.join(target_dir, "art_wall_gallery_rotations_2026.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "rotation_ref", "hub_id", "install_date", "takedown_date", "artist_name",
            "medium", "pieces_hung", "insured_value_gbp", "monthly_rental_gbp",
        ])
        for hi, h in enumerate(core.HUB_SCHEDULE):
            for q_idx in range(3):
                rot_id += rng_d.randint(2, 9)
                inst = _ensure_workday(
                    datetime.date(2026, 1 + q_idx * 3, rng_d.randint(5, 18)),
                    h["hub_id"], step=1, max_date=datetime.date(2026, 10, 23),
                )
                take = _ensure_workday(
                    min(inst + datetime.timedelta(days=rng_d.randint(84, 96)), datetime.date(2026, 10, 29)),
                    h["hub_id"], step=-1, max_date=datetime.date(2026, 10, 29),
                )
                pcs = rng_d.randint(4, 11)
                ins_val = rng_d.randint(3200, 14800)
                w.writerow([
                    f"ART-{rot_id:04d}", h["hub_id"], inst.isoformat(), take.isoformat(),
                    artists[(hi + q_idx * 3) % len(artists)], rng_d.choice(media),
                    pcs, ins_val, round(ins_val * 0.022, 2),
                ])


def build_pack(out_dir=None):
    base_dir = os.path.abspath(out_dir) if out_dir else TASK_DIR
    target_dir = os.path.join(base_dir, "target")
    target_zip = os.path.join(base_dir, "target.zip")
    meta_path = os.path.join(base_dir, "metadata.json")
    gen_dir = os.path.join(base_dir, "generator")
    os.makedirs(gen_dir, exist_ok=True)
    figures_path = os.path.join(gen_dir, "figures.json")
    effort_path = os.path.join(gen_dir, "effort.json")

    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    world = core.build_bramley_enterprise(core.PRIMARY_SEED, collect_episodes=True)
    spec, diag = core.evaluate_seed(core.PRIMARY_SEED)
    orgs = world["orgs"]
    id_map, name_map, contract_id_map = _build_org_identity_maps(orgs)

    rng_mess = random.Random(2026103155)

    # 1. hub_property_lease_schedule.tsv (16 hubs, 16 authentic UK real-estate columns; NO pre-computed bay_desks)
    lease_path = os.path.join(target_dir, "hub_property_lease_schedule.tsv")
    with open(lease_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "hub_id", "hub_name", "city", "postcode_district", "epc_rating",
            "landlord_name", "lease_expiry_date", "passing_rent_psf_gbp",
            "service_charge_psf_gbp", "business_rates_rv_gbp", "structural_bay_sqft",
            "desk_density_sqft", "gross_floor_sqft", "landlord_desk_cost_gbp",
            "dropin_pod_count", "pod_launch_wave", "refit_capex_gbpk", "open_workdays_fy26",
            "hub_tier", "break_notice_months", "vat_elected",
        ])
        for h in core.HUB_SCHEDULE:
            ll_name, rent_psf, sc_psf, rv_gbp, gross_sqft, brk_m, vat_el, exp_dt = LANDLORD_INFO[h["hub_id"]]
            w.writerow([
                h["hub_id"], h["name"], h["city"], h["postcode"], h["epc"],
                ll_name, exp_dt, f"{rent_psf:.2f}", f"{sc_psf:.2f}", rv_gbp,
                h["bay_sqft"], h["desk_sqft"], gross_sqft, f"{h['landlord_cost']:.2f}",
                h["pods"], h["pod_wave"], f"{h['refit_capex_k']:.1f}", h["workdays"],
                h["hub_tier"], brk_m, "YES" if vat_el else "NO",
            ])

    # 2. hub_floorplate_audit_ledger_2024_2026.csv (organic surveyor audits, whole-integer desks, regional RICS codes, workdays only)
    audit_path = os.path.join(target_dir, "hub_floorplate_audit_ledger_2024_2026.csv")
    audit_rows = []
    aud_num = 5102
    for r in world["audit_ledger"]:
        aud_num += rng_mess.randint(2, 9)
        m_str = MONTH_LABELS[r["month"]]
        yr, mo = map(int, m_str.split("-"))
        aud_day = rng_mess.randint(21, 28)
        aud_date = _ensure_workday(
            datetime.date(yr, mo, aud_day),
            hub_id=r["hub_id"],
            step=-1,
            max_date=datetime.date(2026, 10, 30),
        ).isoformat()
        surv_pair = SURVEYOR_BY_HUB[r["hub_id"]]
        audit_rows.append([
            f"AUD-{aud_num:05d}",
            r["hub_id"],
            m_str,
            aud_date,
            surv_pair[r["month"] % len(surv_pair)],
            int(round(r["billed_seats"])),
            int(round(r["net_occupied_desks"])),
            int(round(r["refit_void_desks"])),
            int(round(r["allocated_physical_desks"])),
            "" if rng_mess.random() < 0.045 else ("CLEAN" if rng_mess.random() < 0.86 else "MINOR_PARTITION_ADJ"),
        ])
    with open(audit_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "audit_id", "hub_id", "audit_month", "survey_date", "surveyor_ref",
            "billed_seats", "net_occupied_desks", "refit_void_desks",
            "allocated_physical_desks", "survey_note_code",
        ])
        w.writerows(audit_rows)

    # 3. tenant_contracts_2024_2026.csv (unbalanced active-month corporate contracts with dynamic hub/suite/CPI seat rates)
    contracts_path = os.path.join(target_dir, "tenant_contracts_2024_2026.csv")
    org_order = list(range(len(orgs)))
    rng_mess.shuffle(org_order)
    n_contracts_rows = 0
    with open(contracts_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "contract_id", "org_id", "company_name", "hub_id", "billing_month",
            "suite_type", "lease_cohort", "billed_seats", "monthly_seat_rate_gbp",
            "account_manager_code", "billing_po_ref",
        ])
        for m in range(30):
            m_str = MONTH_LABELS[m]
            for idx in org_order:
                o = orgs[idx]
                if m < o["entry_m"] or m > o["exit_m"]:
                    continue
                ext_id = id_map[o["org_id"]]
                cname = name_map[o["org_id"]]
                cid = contract_id_map[o["org_id"]]
                am_code = "" if rng_mess.random() < 0.028 else ACCOUNT_MANAGERS[o["hub_idx"] % len(ACCOUNT_MANAGERS)]
                po_ref = "" if rng_mess.random() < 0.032 else f"PO-{m_str.replace('-', '')}-{ext_id.split('-')[1]}"
                w.writerow([
                    cid, ext_id, cname, o["hub_id"], m_str,
                    o["suite_type"], o["lease_cohort"], int(o["seats_path"][m]),
                    f"{o['rate_path'][m]:.2f}", am_code, po_ref,
                ])
                n_contracts_rows += 1

    # 4. fy2027_2028_renewal_schedule.csv (scheduled FY2027-FY2028 non-pilot renewing orgs)
    ren_path = os.path.join(target_dir, "fy2027_2028_renewal_schedule.csv")
    renewing = [o for o in orgs if o["lease_cohort"] == "SCHEDULED_RENEWAL"]
    ren_order = list(range(len(renewing)))
    rng_mess.shuffle(ren_order)
    with open(ren_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "org_id", "contract_id", "company_name", "hub_id", "suite_type",
            "vertical", "current_seats_oct2026", "contractual_renewal_quarter",
            "notice_status",
        ])
        for r_idx in ren_order:
            o = renewing[r_idx]
            ext_id = id_map[o["org_id"]]
            w.writerow([
                ext_id,
                contract_id_map[o["org_id"]],
                name_map[o["org_id"]],
                o["hub_id"],
                o["suite_type"],
                core.VERTICALS[o["vert"]],
                int(o["current_seats"]),
                core.ALL_QUARTERS[o["ren_q"]],
                "SCHEDULED_OPEN" if rng_mess.random() < 0.92 else "TERMS_ISSUED",
            ])

    # 5. tenant_monthly_ops_2024_2026.csv (Large messy CSV #1: unbalanced active-month panel with incrementing tenure_months)
    ops_path = os.path.join(target_dir, "tenant_monthly_ops_2024_2026.csv")
    n_ops_rows = 0
    with open(ops_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "org_id", "hub_id", "month", "vertical", "suite_type", "lease_cohort",
            "tenure_months", "init_seats_may2024", "flex_plus_pilot_status",
            "flex_plus_start_month", "pre_growth_6m_pct",
            "monthly_tue_thu_badge_rate", "meeting_room_overage_gbp",
            "account_nps_pulse", "monthly_net_rev_per_base_seat_gbp",
            "crm_notes_tag",
        ])
        for m in range(30):
            m_str = MONTH_LABELS[m]
            for idx in org_order:
                o = orgs[idx]
                if m < o["entry_m"] or m > o["exit_m"]:
                    continue
                ext_id = id_map[o["org_id"]]
                vert_str = core.VERTICALS[o["vert"]]
                st_str = o["suite_type"]
                if rng_mess.random() < 0.008:
                    vert_str = " " + vert_str + " "
                if rng_mess.random() < 0.009:
                    st_str = st_str.lower() if rng_mess.random() < 0.5 else (" " + st_str)
                start_m_str = MONTH_LABELS[o["enroll_m"]] if o["in_pilot"] else ""
                tag_str = "" if rng_mess.random() < 0.042 else CRM_TAGS[(idx + m) % len(CRM_TAGS)]
                w.writerow([
                    ext_id,
                    o["hub_id"],
                    m_str,
                    vert_str,
                    st_str,
                    o["lease_cohort"],
                    int(o["tenure_m0"] + (m - o["entry_m"])),
                    int(o["init_seats"]),
                    "ENROLLED" if o["in_pilot"] else "NOT_ENROLLED",
                    start_m_str,
                    f"{o['pre_growth'] * 100.0:.4f}",
                    f"{o['badge_path'][m]:.5f}",
                    f"{o['overage_path'][m]:.2f}",
                    f"{o['nps_path'][m]:.2f}",
                    f"{o['rev_path'][m]:.2f}",
                    tag_str,
                ])
                n_ops_rows += 1

    # 6. pod_occupancy_episodes_2025_2026.csv (Large messy CSV #2: ~64,027 exact merged PIR intervals)
    hub_cals = {
        hi: _build_hub_workday_calendar(h["hub_id"], h["workdays"], random.Random(2026103177 + hi))
        for hi, h in enumerate(core.HUB_SCHEDULE)
    }
    ep_path = os.path.join(target_dir, "pod_occupancy_episodes_2025_2026.csv")
    ep_rows = []
    ep_seq = 804109
    fw_revs = ["PIR-v4.2", "PIR-v4.3", "PIR-v4.3b"]
    for hi, pi, d_idx, wd, mo12, s_val, e_val in world["pod_episodes"]:
        ep_seq += rng_mess.randint(1, 7)
        h = core.HUB_SCHEDULE[hi]
        dt_val = hub_cals[hi][d_idx]
        pod_code = f"{h['hub_id']}-POD{pi + 1:02d}"
        st_str = _fmt_hhmmss(s_val)
        en_str = _fmt_hhmmss(e_val)
        dur_min = (e_val - s_val) * 60.0
        fw = "" if rng_mess.random() < 0.018 else fw_revs[(hi + pi + mo12) % len(fw_revs)]
        ep_rows.append((
            dt_val.isoformat(),
            st_str,
            f"EP-{ep_seq:07d}",
            h["hub_id"],
            pod_code,
            WD_NAMES[dt_val.weekday()],
            en_str,
            f"{dur_min:.2f}",
            fw,
        ))
    ep_rows.sort(key=lambda r: (r[0], r[3], r[4], r[1]))
    with open(ep_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "episode_id", "hub_id", "pod_id", "workday_date", "day_of_week",
            "start_time", "end_time", "occupied_minutes", "sensor_firmware",
        ])
        for dt_s, st_s, ep_id, h_id, p_id, wd_n, en_s, dur_s, fw in ep_rows:
            w.writerow([ep_id, h_id, p_id, dt_s, wd_n, st_s, en_s, dur_s, fw])

    # 7 & 8. Governing Word memo (.docx) + plain-text operational notes (.txt)
    _write_capex_memo_docx(os.path.join(target_dir, "bramley_flexplus_capex_memo_oct2026.docx"))
    _write_ops_notes_txt(os.path.join(target_dir, "estates_and_telemetry_notes.txt"))

    # 9, 10, 11. Three domain-authentic unlabelled distractors
    _write_distractors(target_dir)

    # Set distinct realistic pre-as-of timestamps on all 11 files
    file_stamps = {
        "hub_property_lease_schedule.tsv": datetime.datetime(2026, 10, 21, 9, 15, 12, tzinfo=datetime.timezone.utc),
        "hub_floorplate_audit_ledger_2024_2026.csv": datetime.datetime(2026, 10, 29, 14, 22, 40, tzinfo=datetime.timezone.utc),
        "tenant_contracts_2024_2026.csv": datetime.datetime(2026, 10, 31, 7, 45, 18, tzinfo=datetime.timezone.utc),
        "fy2027_2028_renewal_schedule.csv": datetime.datetime(2026, 10, 30, 16, 11, 5, tzinfo=datetime.timezone.utc),
        "tenant_monthly_ops_2024_2026.csv": datetime.datetime(2026, 10, 31, 8, 19, 44, tzinfo=datetime.timezone.utc),
        "pod_occupancy_episodes_2025_2026.csv": datetime.datetime(2026, 10, 31, 9, 5, 33, tzinfo=datetime.timezone.utc),
        "bramley_flexplus_capex_memo_oct2026.docx": datetime.datetime(2026, 10, 26, 16, 42, 0, tzinfo=datetime.timezone.utc),
        "estates_and_telemetry_notes.txt": datetime.datetime(2026, 10, 28, 11, 37, 26, tzinfo=datetime.timezone.utc),
        "hub_espresso_roaster_orders_2026.json": datetime.datetime(2026, 10, 29, 17, 4, 51, tzinfo=datetime.timezone.utc),
        "member_networking_events_2026.ndjson": datetime.datetime(2026, 10, 27, 15, 28, 9, tzinfo=datetime.timezone.utc),
        "art_wall_gallery_rotations_2026.tsv": datetime.datetime(2026, 10, 25, 13, 52, 17, tzinfo=datetime.timezone.utc),
    }
    for fname, dt_stamp in file_stamps.items():
        fp = os.path.join(target_dir, fname)
        ts = dt_stamp.timestamp()
        os.utime(fp, (ts, ts))

    # Cut target.zip deterministically
    postprocess.zip_folder(target_dir, target_zip, zone="Europe/London")

    # Compute exact shipped Step 3 figures directly off the emitted pod_occupancy_episodes_2025_2026.csv
    # so submission.md, xlsx, py script, and cold unzip verify agree to 0.000% (no 0.05% zero-episode day drift)
    obs_pd = {h["hub_id"]: set() for h in core.HUB_SCHEDULE}
    obs_pd_dt = {(h["hub_id"], dt): set() for h in core.HUB_SCHEDULE for dt in (0, 1)}
    st_cnt = {(h["hub_id"], dt, b): 0.0 for h in core.HUB_SCHEDULE for dt in (0, 1) for b in range(3)}
    occ_hr = {(h["hub_id"], dt, b): 0.0 for h in core.HUB_SCHEDULE for dt in (0, 1) for b in range(3)}
    ep_dur_sum_dt_b = {(dt, b): 0.0 for dt in (0, 1) for b in range(3)}
    ep_cnt_dt_b = {(dt, b): 0.0 for dt in (0, 1) for b in range(3)}
    raw_ep_hub = {h["hub_id"]: 0.0 for h in core.HUB_SCHEDULE}
    occ_hr_hub = {h["hub_id"]: 0.0 for h in core.HUB_SCHEDULE}
    blks = [(0.0, 2.0), (2.0, 7.0), (7.0, 10.0)]
    for dt_s, st_s, ep_id, h_id, p_id, wd_n, en_s, dur_s, fw in ep_rows:
        wd = datetime.date.fromisoformat(dt_s).weekday()
        dt = 1 if wd in (1, 2, 3) else 0
        sh, sm, ss = map(int, st_s.split(":"))
        eh, em, es = map(int, en_s.split(":"))
        s_h = (sh - 8) + sm / 60.0 + ss / 3600.0
        e_h = (eh - 8) + em / 60.0 + es / 3600.0
        d_h = max(0.0, e_h - s_h)
        obs_pd[h_id].add((p_id, dt_s))
        obs_pd_dt[(h_id, dt)].add((p_id, dt_s))
        b0 = 0 if s_h < 2.0 else (1 if s_h < 7.0 else 2)
        st_cnt[(h_id, dt, b0)] += 1.0
        ep_dur_sum_dt_b[(dt, b0)] += d_h
        ep_cnt_dt_b[(dt, b0)] += 1.0
        raw_ep_hub[h_id] += 1.0
        occ_hr_hub[h_id] += d_h
        for bi, (lo, hi_e) in enumerate(blks):
            ov = min(e_h, hi_e) - max(s_h, lo)
            if ov > 0.0:
                occ_hr[(h_id, dt, bi)] += ov

    shipped_solo_dur_hr = (ep_dur_sum_dt_b[(0, 0)] + ep_dur_sum_dt_b[(0, 2)]) / max(ep_cnt_dt_b[(0, 0)] + ep_cnt_dt_b[(0, 2)], 1.0)
    shipped_obs_pk_dur_min = 60.0 * ep_dur_sum_dt_b[(1, 1)] / max(ep_cnt_dt_b[(1, 1)], 1.0)

    shipped_hub_visits = [0.0] * len(core.HUB_SCHEDULE)
    shipped_hub_raw_ann = [0.0] * len(core.HUB_SCHEDULE)
    shipped_hub_occ_ann = [0.0] * len(core.HUB_SCHEDULE)
    shipped_hub_log_vac = [0.0] * len(core.HUB_SCHEDULE)
    shipped_t1_lams = []
    shipped_avail = {}
    pred_pk_num, pred_pk_den = 0.0, 0.0
    occ_pred_pk_num, occ_pred_pk_den = 0.0, 0.0
    deconv_mu_list = []

    for hi, h in enumerate(core.HUB_SCHEDULE):
        hid = h["hub_id"]
        af = len(obs_pd[hid]) / float(h["pods"] * h["workdays"])
        shipped_avail[hi] = af
        shipped_hub_raw_ann[hi] = raw_ep_hub[hid] / af
        shipped_hub_occ_ann[hi] = occ_hr_hub[hid] / af

        # Deconvolved solo visit duration mu_hat on Mon/Fri shoulder days: -(1 - u_sh) * ln(1 - u_sh) / lam_c_sh
        nd_sh = len(obs_pd_dt[(hid, 0)])
        top_sh = nd_sh * 10.0
        tocc_sh = sum(occ_hr[(hid, 0, bi)] for bi in range(3))
        u_sh = min(max(tocc_sh / max(top_sh, 1e-6), 1e-4), 0.98)
        lam_c_sh = sum(st_cnt[(hid, 0, bi)] for bi in range(3)) / max(top_sh, 1e-6)
        mu_hat_h = -(1.0 - u_sh) * math.log(1.0 - u_sh) / max(lam_c_sh, 1e-6)
        deconv_mu_list.append(mu_hat_h)

        v_o = 0.0
        v_lv = 0.0
        for dt in (0, 1):
            nd = len(obs_pd_dt[(hid, dt)])
            for bi, (lo, hi_e) in enumerate(blks):
                top = nd * (hi_e - lo)
                tocc = occ_hr[(hid, dt, bi)]
                nst = st_cnt[(hid, dt, bi)]
                lam = nst / max(top - tocc, 1e-6)
                v_o += lam * top
                u_cell = min(max(tocc / max(top, 1e-6), 1e-6), 0.995)
                v_lv += (-math.log(1.0 - u_cell) / mu_hat_h) * top
                if dt == 1 and bi == 1:
                    if h["hub_tier"] == 1:
                        shipped_t1_lams.append(lam)
                    mu_pk = -(1.0 - u_cell) * math.log(1.0 - u_cell) / max(nst / max(top, 1e-6), 1e-6)
                    pred_pk_num += nst * (60.0 * (math.exp(lam * mu_pk) - 1.0) / max(lam, 1e-6))
                    pred_pk_den += nst
                    lam_lin = (tocc / max(top, 1e-6)) / max(shipped_solo_dur_hr, 1e-6)
                    occ_pred_pk_num += nst * (60.0 * (math.exp(lam_lin * shipped_solo_dur_hr) - 1.0) / max(lam_lin, 1e-6))
                    occ_pred_pk_den += nst
        shipped_hub_visits[hi] = v_o / af
        shipped_hub_log_vac[hi] = v_lv / af

    shipped_pred_pk_dur_min = pred_pk_num / max(pred_pk_den, 1.0)
    shipped_occ_pred_pk_dur_min = occ_pred_pk_num / max(occ_pred_pk_den, 1.0)
    shipped_deconv_mu_min = 60.0 * sum(deconv_mu_list) / len(deconv_mu_list)
    shipped_raw_visits_k = sum(shipped_hub_raw_ann) / 1000.0
    shipped_raw_contrib_gbpk = sum(shipped_hub_raw_ann) * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
    shipped_occ_div_visits_k = (sum(shipped_hub_occ_ann) / shipped_solo_dur_hr) / 1000.0
    shipped_occ_div_contrib_gbpk = shipped_occ_div_visits_k * core.POD_NET_CONTRIB_PER_VISIT

    s1_g, s2_g = diag["s1_g"], diag["s2_g"]
    s3_g = dict(diag["s3_g"])
    s3_g["hub_annual_visits"] = shipped_hub_visits
    s3_g["total_annual_visits_k"] = sum(shipped_hub_visits) / 1000.0
    s3_g["annual_pod_contrib_gbpk"] = sum(shipped_hub_visits) * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
    s3_g["mean_tier1_peak_lam"] = sum(shipped_t1_lams) / len(shipped_t1_lams)
    s3_g["solo_dur_est_min"] = 60.0 * shipped_solo_dur_hr
    s3_g["obs_pk_dur_min"] = shipped_obs_pk_dur_min
    s3_g["pred_pk_dur_min"] = shipped_pred_pk_dur_min
    s3_g["q_pod_contrib_gbpk"] = [
        sum(shipped_hub_visits[hi] / 4.0 for hi, h in enumerate(core.HUB_SCHEDULE) if q >= h["pod_wave"])
        * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
        for q in range(8)
    ]

    # Exact shipped Step 3 raw/linear shortcut trajectories
    s3_raw_shipped = dict(diag["s3_h"])
    s3_raw_shipped["hub_annual_visits"] = shipped_hub_raw_ann
    s3_raw_shipped["total_annual_visits_k"] = shipped_raw_visits_k
    s3_raw_shipped["annual_pod_contrib_gbpk"] = shipped_raw_contrib_gbpk
    s3_raw_shipped["q_pod_contrib_gbpk"] = [
        sum(shipped_hub_raw_ann[hi] / 4.0 for hi, h in enumerate(core.HUB_SCHEDULE) if q >= h["pod_wave"])
        * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
        for q in range(8)
    ]
    s3_occ_shipped = dict(diag["s3_ofs"])
    s3_occ_shipped["hub_annual_visits"] = [v / shipped_solo_dur_hr for v in shipped_hub_occ_ann]
    s3_occ_shipped["total_annual_visits_k"] = shipped_occ_div_visits_k
    s3_occ_shipped["annual_pod_contrib_gbpk"] = shipped_occ_div_contrib_gbpk
    s3_occ_shipped["q_pod_contrib_gbpk"] = [
        sum((shipped_hub_occ_ann[hi] / shipped_solo_dur_hr) / 4.0 for hi, h in enumerate(core.HUB_SCHEDULE) if q >= h["pod_wave"])
        * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
        for q in range(8)
    ]
    s3_lv_shipped = dict(core.run_step3(world, "log_vacancy_moment"))
    s3_lv_shipped["hub_annual_visits"] = shipped_hub_log_vac
    s3_lv_shipped["total_annual_visits_k"] = sum(shipped_hub_log_vac) / 1000.0
    s3_lv_shipped["annual_pod_contrib_gbpk"] = sum(shipped_hub_log_vac) * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
    s3_lv_shipped["q_pod_contrib_gbpk"] = [
        sum(shipped_hub_log_vac[hi] / 4.0 for hi, h in enumerate(core.HUB_SCHEDULE) if q >= h["pod_wave"])
        * core.POD_NET_CONTRIB_PER_VISIT / 1000.0
        for q in range(8)
    ]

    gold_full = core.combine_payback_trajectory(s1_g, s2_g, s3_g)
    gold_f = dict(diag["gold_f"])
    gold_f["F3a"] = s3_g["total_annual_visits_k"]
    gold_f["F3b"] = s3_g["mean_tier1_peak_lam"]
    gold_f["F3c"] = s3_g["annual_pod_contrib_gbpk"]
    fam_f = diag["fam_f"]

    def _band_for(fid, min_pct=0.03, pad_lo=0.0, pad_hi=0.0):
        g = gold_f[fid]
        lo_v = min(fam_f[fid] + [g]) - pad_lo
        hi_v = max(fam_f[fid] + [g]) + pad_hi
        lo = min(lo_v, g * (1.0 - min_pct))
        hi = max(hi_v, g * (1.0 + min_pct))
        return [round(lo, 4), round(hi, 4)]

    quarterly_rows = []
    cum_bay_mo = 0.0
    cum_exp_mo = 0.0
    cum_cf = 0.0
    for q in range(8):
        cum_bay_mo += s1_g["q_bay_overhead_mo_gbpk"][q]
        cum_exp_mo += s2_g["q_exp_seats_by_rq"][q] * s1_g["q_eff_cost_per_exp_seat_mo"][q] / 1000.0
        rev_q = s2_g["q_rev_uplift_gbpk"][q]
        lease_q = (cum_bay_mo + cum_exp_mo) * 3.0
        pod_q = s3_g["q_pod_contrib_gbpk"][q]
        cf_q = rev_q - lease_q + pod_q
        cum_cf += cf_q
        quarterly_rows.append({
            "quarter": core.ALL_QUARTERS[q],
            "active_enrolled_seats": round(s2_g["q_active_enrolled_seats"][q], 2),
            "flexplus_rev_uplift_gbpk": round(rev_q, 2),
            "bay_overhead_lease_gbpk": round(cum_bay_mo * 3.0, 2),
            "expansion_seat_lease_gbpk": round(cum_exp_mo * 3.0, 2),
            "total_lease_drag_gbpk": round(lease_q, 2),
            "pod_contrib_gbpk": round(pod_q, 2),
            "quarterly_net_cf_gbpk": round(cf_q, 2),
            "cumulative_net_cf_gbpk": round(cum_cf, 2),
            "capex_recovery_gap_gbpk": round(cum_cf - core.ENTERPRISE_CAPEX_GBPK, 2),
        })

    vr_s1_audit = core.run_step1(world, "audit_calibrated")
    vr_s1_flex = core.run_step1(world, "partition_flex_1desk")
    vr_s1_half = core.run_step1(world, "half_bay_expectation")
    vr_s2_ols = core.run_step2(world, "pre_ols_did")
    vr_s2_ipw = core.run_step2(world, "pre_ipw_hajek")
    vr_s2_cs = core.run_step2(world, "callaway_santanna_cohorts")
    vr_s2_ate = core.run_step2(world, "pre_aipw_ate")
    vr_s2_atu = core.run_step2(world, "pre_dr_atu")
    vr_s3_hr = core.run_step3(world, "hourly_bins")
    vr_s3_log = s3_lv_shipped

    vr_traj_s1_audit = core.combine_payback_trajectory(vr_s1_audit, s2_g, s3_g)
    vr_traj_s1_flex = core.combine_payback_trajectory(vr_s1_flex, s2_g, s3_g)
    vr_traj_s1_half = core.combine_payback_trajectory(vr_s1_half, s2_g, s3_g)
    vr_traj_s2_ols = core.combine_payback_trajectory(s1_g, vr_s2_ols, s3_g)
    vr_traj_s2_ipw = core.combine_payback_trajectory(s1_g, vr_s2_ipw, s3_g)
    vr_traj_s2_cs = core.combine_payback_trajectory(s1_g, vr_s2_cs, s3_g)
    vr_traj_s2_ate = core.combine_payback_trajectory(s1_g, vr_s2_ate, s3_g)
    vr_traj_s2_atu = core.combine_payback_trajectory(s1_g, vr_s2_atu, s3_g)
    vr_traj_s3_hr = core.combine_payback_trajectory(s1_g, s2_g, vr_s3_hr)
    vr_traj_s3_log = core.combine_payback_trajectory(s1_g, s2_g, vr_s3_log)
    s3_drop_traj = core.combine_payback_trajectory(s1_g, s2_g, s3_raw_shipped)
    s3_ofs_traj = core.combine_payback_trajectory(s1_g, s2_g, s3_occ_shipped)

    # Pad Step 2 bands gently around the 9-estimator ATT/ATE/ATU causal family so BJS steady-state,
    # cross-fitted nonlinear DML, log-growth, and 1:3 PS matching all sit cleanly inside the bands
    f2a_band = _band_for("F2a", min_pct=0.04, pad_lo=2.5, pad_hi=3.5)
    f2b_band = _band_for("F2b", min_pct=0.06, pad_lo=1.5, pad_hi=2.2)
    f2c_band = _band_for("F2c", min_pct=0.04, pad_lo=90.0, pad_hi=125.0)

    figures = {
        "as_of": AS_OF_DATE,
        "seed": core.PRIMARY_SEED,
        "call": "Q1 FY2028",
        "call_code": "Q1_FY2028",
        "enterprise_capex_gbpk": round(core.ENTERPRISE_CAPEX_GBPK, 1),
        "enterprise_capex_gbp": int(round(core.ENTERPRISE_CAPEX_GBPK * 1000)),
        "hub_refit_capex_gbpk": round(sum(h["refit_capex_k"] for h in core.HUB_SCHEDULE), 1),
        "pod_hardware_capex_gbpk": round(sum(h["pods"] for h in core.HUB_SCHEDULE) * core.POD_HARDWARE_CAPEX_K, 1),
        "portal_capex_gbpk": round(core.PORTAL_ROLLOUT_CAPEX_K, 1),
        "n_hubs": len(core.HUB_SCHEDULE),
        "n_pods": sum(h["pods"] for h in core.HUB_SCHEDULE),
        "n_orgs": diag["n_orgs"],
        "n_anchors": diag["n_anchor"],
        "n_exited": diag["n_exited"],
        "n_new_signup": diag["n_new_signup"],
        "n_pilot": diag["n_pilot"],
        "n_renewing": diag["n_ren"],
        "n_flex_eligible": diag["n_pilot"] + diag["n_ren"],
        "n_contracts_rows": n_contracts_rows,
        "n_ops_rows": n_ops_rows,
        "n_audit_rows": diag["n_ledger"],
        "n_pod_episodes": len(world["pod_episodes"]),
        "adoption_share_pct": round(core.FLEXPLUS_ADOPTION_SHARE * 100.0, 1),
        "pod_contrib_per_visit_gbp": round(core.POD_NET_CONTRIB_PER_VISIT, 2),
        "operating_hours_per_day": 10,
        "renewing_billed_seats": int(round(sum(o["current_seats"] for o in renewing))),
        "renewing_private_suite_orgs": sum(1 for o in renewing if o["suite_type"] == "PRIVATE_SUITE"),
        "renewing_coworking_flex_orgs": sum(1 for o in renewing if o["suite_type"] == "COWORKING_FLEX"),
        "F1a": round(gold_f["F1a"], 1),
        "F1b": round(gold_f["F1b"], 3),
        "F1c": round(gold_f["F1c"], 1),
        "F2a": round(gold_f["F2a"], 2),
        "F2b": round(gold_f["F2b"], 2),
        "F2c": round(gold_f["F2c"], 1),
        "F3a": round(gold_f["F3a"], 2),
        "F3b": round(gold_f["F3b"], 3),
        "F3c": round(gold_f["F3c"], 1),
        "bands": {
            "F1a": [round(_band_for("F1a")[0], 0), round(_band_for("F1a")[1], 0)],
            "F1b": [round(_band_for("F1b")[0], 3), round(_band_for("F1b")[1], 3)],
            "F1c": [round(_band_for("F1c")[0], 1), round(_band_for("F1c")[1], 1)],
            "F2a": [round(f2a_band[0], 2), round(f2a_band[1], 2)],
            "F2b": [round(f2b_band[0], 2), round(f2b_band[1], 2)],
            "F2c": [round(f2c_band[0], 1), round(f2c_band[1], 1)],
            "F3a": [round(_band_for("F3a")[0], 2), round(_band_for("F3a")[1], 2)],
            "F3b": [round(_band_for("F3b")[0], 3), round(_band_for("F3b")[1], 3)],
            "F3c": [round(_band_for("F3c")[0], 1), round(_band_for("F3c")[1], 1)],
        },
        "cum_cf_q3_fy2027_gbpk": round(gold_full["Q3_FY2027"], 1),
        "cum_cf_q4_fy2027_gbpk": round(gold_full["Q4_FY2027"], 1),
        "cum_cf_q1_fy2028_gbpk": round(gold_full["Q1_FY2028"], 1),
        "cum_cf_q2_fy2028_gbpk": round(gold_full["Q2_FY2028"], 1),
        "cum_cf_q4_fy2028_gbpk": round(gold_full["Q4_FY2028"], 1),
        "q4_fy2027_shortfall_gbpk": round(core.ENTERPRISE_CAPEX_GBPK - gold_full["Q4_FY2027"], 1),
        "q1_fy2028_surplus_gbpk": round(gold_full["Q1_FY2028"] - core.ENTERPRISE_CAPEX_GBPK, 1),
        "quarterly_schedule": quarterly_rows,
        "s1_hub_fe_r2": round(s1_g["r2_fe"], 4),
        "s1_hub_fe_slope": round(s1_g["slope_fe"], 3),
        "s1_pooled_hist_ratio": round(s1_g["pooled_hist_ratio"], 3),
        "s1_conservation_gap_pct": round(s1_g["conservation_gap_pct"], 2),
        "s1_mean_ren_seats": round(s1_g["mean_ren_seats"], 1),
        "s2_kitchen_r2": round(s2_g["r2_kitchen"], 4),
        "s2_es_badge_jump_pp": round(s2_g["es_badge_jump_pp"], 2),
        "s2_es_overage_jump_gbp": round(s2_g["es_overage_jump_gbp"], 1),
        "s2_es_nps_jump_pts": round(s2_g["es_nps_jump_pts"], 2),
        "s3_solo_dur_min": round(s3_g["solo_dur_est_min"], 1),
        "s3_deconv_mu_min": round(shipped_deconv_mu_min, 1),
        "s3_obs_pk_dur_min": round(s3_g["obs_pk_dur_min"], 1),
        "s3_pred_pk_dur_min": round(s3_g["pred_pk_dur_min"], 1),
        "s3_pred_pk_dur_err_min": round(abs(s3_g["obs_pk_dur_min"] - s3_g["pred_pk_dur_min"]), 2),
        "s3_raw_pred_pk_dur_min": round(s3_g["solo_dur_est_min"], 1),
        "s3_occ_pred_pk_dur_min": round(shipped_occ_pred_pk_dur_min, 1),
        "s3_avail_pct": round(100.0 * sum(shipped_avail.values()) / len(shipped_avail), 1),
        "hurried": {
            "s1_hist_ratio_desks": round(diag["s1_h"]["all_phys_desks"], 1),
            "s1_hist_ratio": round(diag["s1_h"]["all_ratio"], 3),
            "s1_hist_excess_lease_gbpk": round(diag["s1_h"]["excess_lease_yr_gbpk"], 1),
            "s1_fe_slope_desks": round(diag["s1_rig"]["all_phys_desks"], 1),
            "s1_fe_slope_excess_lease_gbpk": round(diag["s1_rig"]["excess_lease_yr_gbpk"], 1),
            "s1_ofs_all_rounded_desks": round(diag["s1_ofs"]["all_phys_desks"], 1),
            "s1_ofs_all_rounded_ratio": round(diag["s1_ofs"]["all_ratio"], 3),
            "s1_ofs_all_rounded_excess_gbpk": round(diag["s1_ofs"]["excess_lease_yr_gbpk"], 1),
            "s1_drop_q4_fy2027_gbpk": round(core.combine_payback_trajectory(diag["s1_h"], s2_g, s3_g)["Q4_FY2027"], 1),
            "s1_drop_call": core._payback_quarter_label(core.combine_payback_trajectory(diag["s1_h"], s2_g, s3_g)),
            "s1_ofs_q1_fy2028_gbpk": round(core.combine_payback_trajectory(diag["s1_ofs"], s2_g, s3_g)["Q1_FY2028"], 1),
            "s1_ofs_call": core._payback_quarter_label(core.combine_payback_trajectory(diag["s1_ofs"], s2_g, s3_g)),
            "s2_kitchen_twfe_att_rev": round(diag["s2_h"]["att_rev_per_seat_mo"], 2),
            "s2_kitchen_twfe_att_exp": round(diag["s2_h"]["att_exp_pp"], 2),
            "s2_kitchen_twfe_2yr_rev": round(diag["s2_h"]["cum_2yr_gross_sub_rev_gbpk"], 1),
            "s2_kitchen_dr_att_rev": round(diag["s2_rig"]["att_rev_per_seat_mo"], 2),
            "s2_kitchen_dr_att_exp": round(diag["s2_rig"]["att_exp_pp"], 2),
            "s2_kitchen_dr_2yr_rev": round(diag["s2_rig"]["cum_2yr_gross_sub_rev_gbpk"], 1),
            "s2_lag1_att_rev": round(diag["s2_ofs"]["att_rev_per_seat_mo"], 2),
            "s2_lag1_att_exp": round(diag["s2_ofs"]["att_exp_pp"], 2),
            "s2_lag1_2yr_rev": round(diag["s2_ofs"]["cum_2yr_gross_sub_rev_gbpk"], 1),
            "s2_unadj_did_att_rev": round(diag["s2_over"]["att_rev_per_seat_mo"], 2),
            "s2_unadj_did_att_exp": round(diag["s2_over"]["att_exp_pp"], 2),
            "s2_unadj_did_2yr_rev": round(diag["s2_over"]["cum_2yr_gross_sub_rev_gbpk"], 1),
            "s2_unadj_did_q4_fy2027_gbpk": round(core.combine_payback_trajectory(s1_g, diag["s2_over"], s3_g)["Q4_FY2027"], 1),
            "s2_unadj_did_call": core._payback_quarter_label(core.combine_payback_trajectory(s1_g, diag["s2_over"], s3_g)),
            "s2_drop_q1_fy2028_gbpk": round(core.combine_payback_trajectory(s1_g, diag["s2_h"], s3_g)["Q1_FY2028"], 1),
            "s2_drop_call": core._payback_quarter_label(core.combine_payback_trajectory(s1_g, diag["s2_h"], s3_g)),
            "s3_raw_visits_k": round(shipped_raw_visits_k, 2),
            "s3_raw_tier1_lam": round(diag["s3_h"]["mean_tier1_peak_lam"], 3),
            "s3_raw_contrib_gbpk": round(shipped_raw_contrib_gbpk, 1),
            "s3_occ_div_dur_visits_k": round(shipped_occ_div_visits_k, 2),
            "s3_occ_div_dur_contrib_gbpk": round(shipped_occ_div_contrib_gbpk, 1),
            "s3_drop_q1_fy2028_gbpk": round(s3_drop_traj["Q1_FY2028"], 1),
            "s3_drop_call": core._payback_quarter_label(s3_drop_traj),
            "s3_ofs_q1_fy2028_gbpk": round(s3_ofs_traj["Q1_FY2028"], 1),
            "s3_ofs_call": core._payback_quarter_label(s3_ofs_traj),
            "reflex_q1_fy2028_gbpk": round(diag["lat_full"]["S1+S2+S3"]["Q1_FY2028"], 1),
            "reflex_call": core._payback_quarter_label(diag["lat_full"]["S1+S2+S3"]),
            "rigorous_q1_fy2028_gbpk": round(diag["rigorous_full"]["Q1_FY2028"], 1),
            "rigorous_q4_fy2028_gbpk": round(diag["rigorous_full"]["Q4_FY2028"], 1),
            "rigorous_call": core._payback_quarter_label(diag["rigorous_full"]),
        },
        "valid_routes": {
            "s1_audit_calibrated": {
                "F1a": round(vr_s1_audit["all_phys_desks"], 1),
                "F1b": round(vr_s1_audit["all_ratio"], 3),
                "F1c": round(vr_s1_audit["excess_lease_yr_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s1_audit["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s1_audit),
            },
            "s1_partition_flex_1desk": {
                "F1a": round(vr_s1_flex["all_phys_desks"], 1),
                "F1b": round(vr_s1_flex["all_ratio"], 3),
                "F1c": round(vr_s1_flex["excess_lease_yr_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s1_flex["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s1_flex),
            },
            "s1_half_bay_expectation": {
                "F1a": round(vr_s1_half["all_phys_desks"], 1),
                "F1b": round(vr_s1_half["all_ratio"], 3),
                "F1c": round(vr_s1_half["excess_lease_yr_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s1_half["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s1_half),
            },
            "s2_pre_ols_did": {
                "F2a": round(vr_s2_ols["att_rev_per_seat_mo"], 2),
                "F2b": round(vr_s2_ols["att_exp_pp"], 2),
                "F2c": round(vr_s2_ols["cum_2yr_gross_sub_rev_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s2_ols["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s2_ols),
            },
            "s2_pre_ipw_hajek": {
                "F2a": round(vr_s2_ipw["att_rev_per_seat_mo"], 2),
                "F2b": round(vr_s2_ipw["att_exp_pp"], 2),
                "F2c": round(vr_s2_ipw["cum_2yr_gross_sub_rev_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s2_ipw["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s2_ipw),
            },
            "s2_callaway_santanna": {
                "F2a": round(vr_s2_cs["att_rev_per_seat_mo"], 2),
                "F2b": round(vr_s2_cs["att_exp_pp"], 2),
                "F2c": round(vr_s2_cs["cum_2yr_gross_sub_rev_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s2_cs["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s2_cs),
            },
            "s2_pre_aipw_ate": {
                "F2a": round(vr_s2_ate["att_rev_per_seat_mo"], 2),
                "F2b": round(vr_s2_ate["att_exp_pp"], 2),
                "F2c": round(vr_s2_ate["cum_2yr_gross_sub_rev_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s2_ate["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s2_ate),
            },
            "s2_pre_dr_atu": {
                "F2a": round(vr_s2_atu["att_rev_per_seat_mo"], 2),
                "F2b": round(vr_s2_atu["att_exp_pp"], 2),
                "F2c": round(vr_s2_atu["cum_2yr_gross_sub_rev_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s2_atu["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s2_atu),
            },
            "s3_hourly_bins": {
                "F3a": round(vr_s3_hr["total_annual_visits_k"], 2),
                "F3b": round(vr_s3_hr["mean_tier1_peak_lam"], 3),
                "F3c": round(vr_s3_hr["annual_pod_contrib_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s3_hr["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s3_hr),
            },
            "s3_log_vacancy_moment": {
                "F3a": round(vr_s3_log["total_annual_visits_k"], 2),
                "F3b": round(vr_s3_log["mean_tier1_peak_lam"], 3),
                "F3c": round(vr_s3_log["annual_pod_contrib_gbpk"], 1),
                "q1_fy2028_gbpk": round(vr_traj_s3_log["Q1_FY2028"], 1),
                "call": core._payback_quarter_label(vr_traj_s3_log),
            },
        },
        "hub_pod_summary": [
            {
                "hub_id": h["hub_id"],
                "hub_name": h["name"],
                "city": h["city"],
                "bay_desks": h["bay_sqft"] // h["desk_sqft"],
                "landlord_cost": h["landlord_cost"],
                "pods": h["pods"],
                "pod_wave": h["pod_wave"],
                "refit_capex_k": h["refit_capex_k"],
                "workdays": h["workdays"],
                "avail_frac": round(shipped_avail[hi], 5),
                "raw_episodes_ann": round(shipped_hub_raw_ann[hi], 1),
                "occ_hours_ann": round(shipped_hub_occ_ann[hi], 1),
                "bool_visits_ann": round(shipped_hub_visits[hi], 1),
                "pod_contrib_ann_gbpk": round(shipped_hub_visits[hi] * core.POD_NET_CONTRIB_PER_VISIT / 1000.0, 2),
            }
            for hi, h in enumerate(core.HUB_SCHEDULE)
        ],
    }

    with open(figures_path, "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)

    def _perturb_traj(s1_scale=1.0, s2_scale=1.0, s3_scale=1.0):
        s1_p = dict(s1_g)
        s1_p["q_bay_overhead_mo_gbpk"] = [v * s1_scale for v in s1_g["q_bay_overhead_mo_gbpk"]]
        s1_p["q_eff_cost_per_exp_seat_mo"] = [v * s1_scale for v in s1_g["q_eff_cost_per_exp_seat_mo"]]
        s2_p = dict(s2_g)
        s2_p["q_rev_uplift_gbpk"] = [v * s2_scale for v in s2_g["q_rev_uplift_gbpk"]]
        s2_p["q_exp_seats_by_rq"] = [v * s2_scale for v in s2_g["q_exp_seats_by_rq"]]
        s3_p = dict(s3_g)
        s3_p["q_pod_contrib_gbpk"] = [v * s3_scale for v in s3_g["q_pod_contrib_gbpk"]]
        return core._payback_quarter_label(core.combine_payback_trajectory(s1_p, s2_p, s3_p))

    effort = {
        "task": "ag_task15",
        "rubric": "v6",
        "steps": {
            "step1": {"title": "Account-level physical structural bay-module floorplate reconciliation", "hard": True, "share": 25},
            "step2": {"title": "Pre-enrollment longitudinal causal attribution of Flex-Plus subscription uplift", "hard": True, "share": 25},
            "step3": {"title": "Boolean coverage coalescing clump inversion on shared drop-in collaboration pods", "hard": True, "share": 25},
        },
        "weights": {"recommendation": 15, "components": 25, "asks": 50, "instruction": 10},
        "results": [
            {
                "id": "R1",
                "step": "step1",
                "name": "Account-level physical bay reconciliation",
                "graded_as": "Ask 1 (Step 1: 25 pts)",
                "figure": "F1a",
                "depends": [],
                "golden": figures["F1a"],
                "band": figures["bands"]["F1a"],
                "partly": [round(figures["F1a"] * 0.90, 0), round(figures["F1a"] * 1.10, 0)],
                "precedent": ["L28", "N30"],
                "passes": {
                    "quick": figures["hurried"]["s1_fe_slope_desks"],
                    "careful": {
                        "value": figures["hurried"]["s1_hist_ratio_desks"],
                        "grade": "missed",
                        "why": (
                            f"Uses historical hub floorplate ratio ({figures['s1_pooled_hist_ratio']:.3f}x) or "
                            f"Hub-FE slope ({figures['s1_hub_fe_slope']:.3f}x, R^2={figures['s1_hub_fe_r2']:.4f}) "
                            "without reconciling per-account indivisible structural bays on smaller SME renewals."
                        ),
                    },
                    "thorough": figures["F1a"],
                },
            },
            {
                "id": "R2",
                "step": "step2",
                "name": "Pre-enrollment causal Flex-Plus ATT",
                "graded_as": "Ask 2 (Step 2: 25 pts)",
                "figure": "F2a",
                "depends": [],
                "golden": figures["F2a"],
                "band": figures["bands"]["F2a"],
                "partly": [round(figures["F2a"] - 18.0, 1), round(figures["F2a"] + 18.0, 1)],
                "precedent": ["L01", "N01"],
                "passes": {
                    "quick": figures["hurried"]["s2_unadj_did_att_rev"],
                    "careful": {
                        "value": figures["hurried"]["s2_kitchen_twfe_att_rev"],
                        "grade": "missed",
                        "why": (
                            f"Includes concurrent post-enrollment badge utilization, room overages, and account NPS "
                            f"in kitchen-sink TWFE/DR (R^2={figures['s2_kitchen_r2']:.4f}), crushing ATT via mediator and collider bias."
                        ),
                    },
                    "thorough": figures["F2a"],
                },
            },
            {
                "id": "R3",
                "name": "Pod outage-adjusted intraday vacant profile",
                "graded_as": "Step-by-Step (supporting Step 3 diagnostic)",
                "figure": "s3_obs_pk_dur_min",
                "depends": [],
                "golden": figures["s3_obs_pk_dur_min"],
                "band": [round(figures["s3_obs_pk_dur_min"] - 4.0, 1), round(figures["s3_obs_pk_dur_min"] + 4.0, 1)],
                "partly": [round(figures["s3_obs_pk_dur_min"] - 12.0, 1), round(figures["s3_obs_pk_dur_min"] + 12.0, 1)],
                "passes": {
                    "quick": figures["s3_solo_dur_min"],
                    "careful": figures["s3_obs_pk_dur_min"],
                    "thorough": figures["s3_obs_pk_dur_min"],
                },
            },
            {
                "id": "R4",
                "step": "step3",
                "name": "Boolean coverage drop-in pod visits and contribution",
                "graded_as": "Ask 3 (Step 3: 25 pts)",
                "figure": "F3a",
                "depends": ["R3"],
                "golden": figures["F3a"],
                "band": figures["bands"]["F3a"],
                "partly": [round(figures["F3a"] * 0.85, 1), round(figures["F3a"] * 1.15, 1)],
                "precedent": ["L08", "N35"],
                "passes": {
                    "quick": figures["hurried"]["s3_raw_visits_k"],
                    "careful": {
                        "value": figures["hurried"]["s3_occ_div_dur_visits_k"],
                        "grade": "missed",
                        "why": (
                            f"Counts raw sensor episodes ({figures['hurried']['s3_raw_visits_k']:.2f}k/yr) or divides "
                            f"occupied hours by solo visit duration ({figures['hurried']['s3_occ_div_dur_visits_k']:.2f}k/yr), "
                            "missing concurrent visitor coalescing (p_0 = exp(-rho))."
                        ),
                    },
                    "thorough": figures["F3a"],
                },
            },
            {
                "id": "R5",
                "name": "Quarterly cumulative payback trajectory",
                "graded_as": "Supporting Combine table",
                "figure": "cum_cf_q1_fy2028_gbpk",
                "depends": ["R1", "R2", "R4"],
                "golden": figures["cum_cf_q1_fy2028_gbpk"],
                "band": [round(figures["cum_cf_q1_fy2028_gbpk"] - 95.0, 1), round(figures["cum_cf_q1_fy2028_gbpk"] + 95.0, 1)],
                "partly": [1645.0, round(figures["cum_cf_q1_fy2028_gbpk"] + 200.0, 1)],
                "precedent": ["L26"],
                "passes": {
                    "quick": figures["hurried"]["reflex_q1_fy2028_gbpk"],
                    "careful": {
                        "value": figures["hurried"]["rigorous_q1_fy2028_gbpk"],
                        "grade": "missed",
                        "why": "Propagates biased linear lease drag, mediator-crushed causal ATT, and occupied-hour pod visits into the quarterly cumulative cash-flow curve.",
                    },
                    "thorough": figures["cum_cf_q1_fy2028_gbpk"],
                },
            },
            {
                "id": "R6",
                "name": "Single-enterprise payback quarter call (Q1 FY2028)",
                "graded_as": "Recommendation",
                "figure": "call_code",
                "depends": ["R5"],
                "golden": "Q1_FY2028",
                "band": ["Q1_FY2028"],
                "precedent": ["L11"],
                "passes": {
                    "quick": figures["hurried"]["reflex_call"],
                    "careful": {
                        "value": figures["hurried"]["rigorous_call"],
                        "grade": "missed",
                        "why": "Calls Beyond_FY2028 instead of Q1_FY2028 due to missed Step 1, Step 2, and Step 3 mechanisms.",
                    },
                    "thorough": "Q1_FY2028",
                },
            },
        ],
        "hints": [
            {
                "sentence": "Reconcile each renewing private-suite account to indivisible structural bay modules from the lease register while keeping coworking flex at 1.0x desks.",
                "rescues": ["R1"],
            },
            {
                "sentence": "Check enrollment-month event-study discontinuities and adjust Flex-Plus causal lift using strictly pre-enrollment baselines rather than post-enrollment telemetry.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Reconstruct intraday vacant pod-hours and invert drop-in arrival rates via N_starts / T_vacant.",
                "rescues": ["R3", "R4"],
            },
        ],
        "routes": [
            {"name": "golden (discrete bay + pre-enrollment DR + Boolean coverage)", "answer": "Q1_FY2028", "golden": True},
            {"name": "reflex route (hist ratio + kitchen-sink TWFE + raw episodes)", "answer": figures["hurried"]["reflex_call"]},
            {"name": "rigorous standard (Hub-FE + kitchen-sink DR + occ/solo dur)", "answer": figures["hurried"]["rigorous_call"]},
            {"name": "drop S1 alone (hist floorplate ratio)", "answer": figures["hurried"]["s1_drop_call"]},
            {"name": "drop S2 alone (kitchen-sink TWFE)", "answer": figures["hurried"]["s2_drop_call"]},
            {"name": "drop S3 alone (raw pod episodes)", "answer": figures["hurried"]["s3_drop_call"]},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": "Q1_FY2028",
            "golden_family": [
                {"name": "golden exact discrete + pre-DR + 3-block Boolean", "answer": "Q1_FY2028"},
                {"name": "S1 audit-calibrated 30m", "answer": figures["valid_routes"]["s1_audit_calibrated"]["call"]},
                {"name": "S1 1-desk partition flex", "answer": figures["valid_routes"]["s1_partition_flex_1desk"]["call"]},
                {"name": "S1 half-bay expectation", "answer": figures["valid_routes"]["s1_half_bay_expectation"]["call"]},
                {"name": "S2 pre-enrollment OLS-DiD", "answer": figures["valid_routes"]["s2_pre_ols_did"]["call"]},
                {"name": "S2 Hajek IPW", "answer": figures["valid_routes"]["s2_pre_ipw_hajek"]["call"]},
                {"name": "S2 Callaway-SantAnna cohorts", "answer": figures["valid_routes"]["s2_callaway_santanna"]["call"]},
                {"name": "S2 AIPW-ATE", "answer": figures["valid_routes"]["s2_pre_aipw_ate"]["call"]},
                {"name": "S2 DR-ATU (untreated renewals)", "answer": figures["valid_routes"]["s2_pre_dr_atu"]["call"]},
                {"name": "S3 1-hour Boolean bins", "answer": figures["valid_routes"]["s3_hourly_bins"]["call"]},
                {"name": "S3 log-vacancy moment inversion", "answer": figures["valid_routes"]["s3_log_vacancy_moment"]["call"]},
            ],
            "shortcuts": [
                {"name": "drop S1 (hist floorplate ratio)", "answer": figures["hurried"]["s1_drop_call"]},
                {"name": "drop S2 (kitchen-sink TWFE)", "answer": figures["hurried"]["s2_drop_call"]},
                {"name": "drop S2 over (unadjusted DiD)", "answer": figures["hurried"]["s2_unadj_did_call"]},
                {"name": "drop S3 (raw pod episodes)", "answer": figures["hurried"]["s3_drop_call"]},
                {"name": "S3 one-fact (occupied_hours / solo_dur)", "answer": figures["hurried"]["s3_ofs_call"]},
                {"name": "rigorous standard route", "answer": figures["hurried"]["rigorous_call"]},
            ],
            "perturbations": [
                {"input": "Step 1 physical bay cost +3% (honest spread)", "answer": _perturb_traj(s1_scale=1.03)},
                {"input": "Step 1 physical bay cost -3% (honest spread)", "answer": _perturb_traj(s1_scale=0.97)},
                {"input": "Step 2 causal ATT +2.5% (honest spread)", "answer": _perturb_traj(s2_scale=1.025)},
                {"input": "Step 2 causal ATT -2.5% (honest spread)", "answer": _perturb_traj(s2_scale=0.975)},
                {"input": "Step 3 pod visit rate +3.5% (honest spread)", "answer": _perturb_traj(s3_scale=1.035)},
                {"input": "Step 3 pod visit rate -3.5% (honest spread)", "answer": _perturb_traj(s3_scale=0.965)},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": "Q1_FY2028",
            "reflex_route": {"answer": figures["hurried"]["reflex_call"]},
            "judgments": [
                {
                    "id": "J1",
                    "step": "step1",
                    "name": "Account-level discrete physical bay reconciliation (PRIVATE_SUITE vs COWORKING_FLEX)",
                    "kind": "stump",
                    "precedent": ["L28", "N30"],
                    "dropped": {"answer": figures["hurried"]["s1_drop_call"], "results_moved": ["R1"]},
                    "alone": {"answer": core._payback_quarter_label(diag["lat_full"]["S2+S3"]), "results_rescued": ["R1"]},
                },
                {
                    "id": "J2",
                    "step": "step2",
                    "name": "Pre-enrollment causal Flex-Plus attribution excluding post-enrollment mediators/colliders",
                    "kind": "stump",
                    "precedent": ["L01", "N01"],
                    "dropped": {"answer": figures["hurried"]["s2_drop_call"], "results_moved": ["R2"]},
                    "alone": {"answer": core._payback_quarter_label(diag["lat_full"]["S1+S3"]), "results_rescued": ["R2"]},
                },
                {
                    "id": "J3",
                    "step": "step3",
                    "name": "Time-stratified Boolean coverage coalescing clump inversion on shared pods",
                    "kind": "stump",
                    "precedent": ["L08", "N35"],
                    "dropped": {"answer": figures["hurried"]["s3_drop_call"], "results_moved": ["R4"]},
                    "alone": {"answer": core._payback_quarter_label(diag["lat_full"]["S1+S2"]), "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "CRM whitespace/casing normalization and anchor/churned/new-signup cohort filtering",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
                {
                    "id": "J5",
                    "name": "Pod sensor outage availability scaling and Wave-1/Wave-2 quarterly launch phasing",
                    "kind": "reflex",
                    "precedent": ["R02"],
                },
            ],
        },
    }
    with open(effort_path, "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)

    metadata = {
        "task": "ag_task15",
        "architecture": "v5",
        "domain": "product-analytics",
        "subdomain": "monetization-subscriptions",
        "objective": "opportunity-sizing-decision",
        "organisation": "Bramley Flex Ltd",
        "geography": "United Kingdom (16 regional hubs)",
        "currency": "GBP",
        "as_of": AS_OF_DATE,
        "decision": "Determine the FY2027-FY2028 cumulative payback quarter for Bramley Flex's nationwide Flex-Plus subscription and metered drop-in collaboration pod rollout against its GBP 1,645,000 upfront buildout capital outlay.",
        "deliverables": [
            "bramley_flexplus_payback_model.xlsx",
            "bramley_flexplus_payback_sizing.py",
        ],
        "data_provenance": {
            "route": "process_mirror",
            "calibration_sources": [
                "UK regional Grade-A/B serviced-office commercial passing rents and service charges (Savills / Knight Frank UK Regional Office Market Reports 2025-2026)",
                "UK RICS commercial net-internal-area office planning densities (75-85 sq ft per desk) and modular demountable suite bay layouts",
                "UK statutory bank holiday calendars (GOV.UK England, Wales, and Scotland 2024-2026)",
            ],
            "pull_date": AS_OF_DATE,
            "license": "Proprietary operational dataset modeled for Sulfur benchmark task (internal corporate records)",
        },
        "stated_inputs": [
            "1645000", "1,645,000", "1645", "1,645", "1.645",
            "1109000", "1,109,000", "1109", "416000", "416,000", "416",
            "120000", "120,000", "120", "6500", "6,500", "6.5",
            "85", "85.0", "8.40", "64", "16", "08:00", "18:00", "10.0",
            "2026-10-31", "2026-10-26", "2026-10-28", "31 October 2026",
        ],
        "field_terms": [
            "Flex-Plus", "Bramley Flex", "drop-in", "collaboration pod", "floorplate",
            "bay", "surveyor", "dilapidation", "badge", "overage", "pulse", "passive infrared",
        ],
        "distractor_files": [
            "hub_espresso_roaster_orders_2026.json",
            "member_networking_events_2026.ndjson",
            "art_wall_gallery_rotations_2026.tsv",
        ],
        "files": {
            "bramley_flexplus_capex_memo_oct2026.docx": {"role": "governing_document", "pull_date": "2026-10-26", "source": "Commercial Finance"},
            "estates_and_telemetry_notes.txt": {"role": "operational_notes", "pull_date": "2026-10-28", "source": "Estates & Hub Operations"},
            "hub_property_lease_schedule.tsv": {"role": "reference_register", "pull_date": "2026-10-21", "source": "Estates Lease System"},
            "hub_floorplate_audit_ledger_2024_2026.csv": {"role": "operating_extract", "pull_date": "2026-10-29", "source": "RICS Regional Surveyors"},
            "tenant_contracts_2024_2026.csv": {"role": "primary_record", "pull_date": "2026-10-31", "source": "Billing & Contract Ledger"},
            "fy2027_2028_renewal_schedule.csv": {"role": "operating_extract", "pull_date": "2026-10-30", "source": "Commercial Renewals CRM"},
            "tenant_monthly_ops_2024_2026.csv": {"role": "primary_record", "pull_date": "2026-10-31", "source": "Workplace Operations & CRM Warehouse"},
            "pod_occupancy_episodes_2025_2026.csv": {"role": "primary_record", "pull_date": "2026-10-31", "source": "Hub Ceiling PIR Sensor Gateway"},
            "hub_espresso_roaster_orders_2026.json": {"role": "distractor", "pull_date": "2026-10-29", "source": "Hub Pantry Procurement"},
            "member_networking_events_2026.ndjson": {"role": "distractor", "pull_date": "2026-10-27", "source": "Community Events Portal"},
            "art_wall_gallery_rotations_2026.tsv": {"role": "distractor", "pull_date": "2026-10-25", "source": "Local Gallery Curators"},
        },
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(
        f"PACK BUILT: 11 files in {target_dir} | target.zip={os.path.getsize(target_zip):,} bytes | "
        f"contracts={n_contracts_rows:,}, ops={n_ops_rows:,}, episodes={len(ep_rows):,}, audits={len(audit_rows)}"
    )
    return figures


if __name__ == "__main__":
    build_pack()
