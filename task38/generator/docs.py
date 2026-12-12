#!/usr/bin/env python3
"""docs.py: Generates the two Office/PDF containers under task38/target/:
  1. straits_escrow_directive_2028.pdf  (LibreOffice Writer via officepdf.build, strictly WHAT-only)
  2. corridor_operating_schedule_2028.xlsx (openpyxl + LibreOffice Calc cached values, normalized in build.py)
Also provides inject_calc_cached_values(xlsx_path) reused by goldens.py.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape as xml_escape

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude",
    "skills",
    "reduce-house-fixes",
    "scripts",
    "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as C  # noqa: E402
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402

# Verbatim WHAT clauses held here for PDF positive-control round-trip verification in checks.py & verify.py
DIRECTIVE_CLAUSES = {
    "window": (
        "The assessment as-of date is 31 December 2027, drawing on closed operational records spanning "
        "1 January 2025 through 31 December 2027 to evaluate calendar year 2028 (1 January 2028 through "
        "31 December 2028). All loss figures are reported in Singapore dollar millions (SGD M), where "
        "one basis point on SGD 1 billion of cleared volume equals SGD 0.10 M."
    ),
    "hygiene": (
        "Where automated SWIFT, MEPS+, or batch clearing retries produce repeated rows bearing an identical "
        "primary record identifier, each unique ledger, suspense, panel, batch, or credential record counts "
        "once. Accounts marked inactive prior to 2025, cancelled entries, and sandbox test entries lie "
        "outside active assessment scope."
    ),
    "perimeter": (
        "General corporate facilities overheads and balance-sheet liquidity funding schedules lie outside "
        "unauthorized anomaly loss scope."
    ),
    "threshold": (
        "Each active payment corridor is evaluated on the additive sum of three disjoint projected "
        "calendar year 2028 unauthorized anomaly loss streams: TotalLoss_2028 = Stream 1 + Stream 2 + "
        "Stream 3. Every corridor whose unrounded projected 2028 total reaches or exceeds SGD 20.00 M "
        "is designated into Mandatory Remediation Escrow for 2028, with no fixed cap on the number of "
        "designated corridors. Corridors below SGD 20.00 M remain on Routine Surveillance."
    ),
    "precision": (
        "Threshold comparisons govern on unrounded SGD M corridor totals, while headline executive "
        "schedules display SGD M values to two decimal places."
    ),
    "stream1": (
        "Stream 1 covers projected calendar year 2028 unmitigated unauthorized payment dispute losses "
        "and unrecovered bilateral off-rail settlement write-downs evaluated under 2028 projected cleared "
        "corridor volumes. Self-clearing operational holiday float that resolves within one to three "
        "business days with full principal recovery produces zero net anomaly write-off and is excluded "
        "from anomaly loss totals."
    ),
    "stream2": (
        "Stream 2 covers projected calendar year 2028 unmitigated unauthorized single-transfer "
        "velocity-evasion losses plus excess unauthorized sub-threshold split-payout anomaly outflows "
        "above routine commercial ERP payroll and supplier batching, evaluated under each corridor's "
        "scheduled 2028 single-transfer velocity-rule intensity and 2028 projected cleared volume. "
        "Authorized commercial payroll runs and routine supplier batch settlements are excluded from "
        "anomaly loss totals."
    ),
    "stream3": (
        "Stream 3 covers projected calendar year 2028 unmitigated unauthorized corporate treasury "
        "account-takeover losses under Straits Interbank Clearing's mandatory FIDO2 hardware-token "
        "policy effective 1 January 2027, scaled to 2028 projected cleared volumes. Under this policy, "
        "active corporate signing credentials transition from legacy keys to FIDO2 hardware tokens upon "
        "scheduled renewal, completion of Board-permitted continuity deferral, or off-cycle replacement, "
        "without retroactive mid-term revocation of active unexpired credentials."
    ),
    "validation": (
        "Forward calendar year 2028 loss projections are grounded in the closed 2025 through 2027 "
        "operational records and tied to the Bank's published 2028 corridor operating schedule, "
        "with all source selections and material assumptions documented for MAS supervisory review."
    ),
    "deliverables": (
        "Escrow operations requires an Excel workbook backing every corridor's 2028 projected loss "
        "breakdown across the three streams, accompanied by a brief formal Word memorandum stating the "
        "designated corridors and supporting evidence for MAS supervisory filing."
    ),
}

ERR_TOKENS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "Err:")


def inject_calc_cached_values(xlsx_path):
    """Evaluate all formulas in xlsx_path using headless LibreOffice Calc, assert zero Calc errors,
    and inject the exact evaluated <v> cached values into xlsx_path's worksheet XMLs before OOXML
    post-processing so value-only readers see every number while live formulas and charts stay intact.
    """
    tmp = tempfile.mkdtemp(prefix="lo-calc-cache-")
    try:
        prof = "file://" + os.path.join(tmp, "profile")
        subprocess.run(
            [
                "soffice",
                f"-env:UserInstallation={prof}",
                "--headless",
                "--convert-to",
                "xlsx",
                "--outdir",
                tmp,
                xlsx_path,
            ],
            check=True,
            capture_output=True,
            timeout=180,
            env=dict(os.environ, TZ="UTC"),
        )
        calc_path = os.path.join(tmp, os.path.basename(xlsx_path))
        wb_val = load_workbook(calc_path, data_only=True)
        wb_frm = load_workbook(xlsx_path, data_only=False)

        cached = {}  # (sheet_idx_1based, cell_coord) -> value
        errors = []
        for s_idx, ws_f in enumerate(wb_frm.worksheets, 1):
            ws_v = wb_val[ws_f.title]
            for row in ws_f.iter_rows():
                for cell in row:
                    if isinstance(cell.value, str) and cell.value.startswith("="):
                        val = ws_v[cell.coordinate].value
                        if val is None:
                            errors.append(f"{ws_f.title}!{cell.coordinate}: None")
                        elif isinstance(val, str) and any(tok in val for tok in ERR_TOKENS):
                            errors.append(f"{ws_f.title}!{cell.coordinate}: {val}")
                        else:
                            cached[(s_idx, cell.coordinate)] = val
        if errors:
            raise RuntimeError("LibreOffice Calc formula errors: " + "; ".join(errors[:8]))

        # Inject <v> into clean openpyxl worksheet XML without altering styles, charts, or part list
        with zipfile.ZipFile(xlsx_path, "r") as zin:
            items = [(info, zin.read(info.filename)) for info in zin.infolist()]

        cell_pat = re.compile(
            rb'<c r="([A-Z]+\d+)"([^>]*)>(<f(?:[^>]*)>.*?</f>)(?:<v>.*?</v>)?</c>',
            re.S,
        )

        new_items = []
        for info, raw in items:
            m_sh = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", info.filename)
            if m_sh:
                s_idx = int(m_sh.group(1))

                def _repl(match):
                    coord = match.group(1).decode("ascii")
                    attrs = match.group(2)
                    ftag = match.group(3)
                    if (s_idx, coord) not in cached:
                        return match.group(0)
                    val = cached[(s_idx, coord)]
                    # Remove any existing t="..." attribute before setting exact type
                    attrs_clean = re.sub(rb' t="[^"]*"', b"", attrs)
                    if isinstance(val, bool):
                        v_bytes = b"1" if val else b"0"
                        return b'<c r="' + match.group(1) + b'"' + attrs_clean + b' t="b">' + ftag + b"<v>" + v_bytes + b"</v></c>"
                    if isinstance(val, (int, float)):
                        v_str = repr(float(val)) if isinstance(val, float) else str(val)
                        return b'<c r="' + match.group(1) + b'"' + attrs_clean + b">" + ftag + b"<v>" + v_str.encode("ascii") + b"</v></c>"
                    v_esc = xml_escape(str(val)).encode("utf-8")
                    return b'<c r="' + match.group(1) + b'"' + attrs_clean + b' t="str">' + ftag + b"<v>" + v_esc + b"</v></c>"

                raw = cell_pat.sub(_repl, raw)
            new_items.append((info, raw))

        with zipfile.ZipFile(xlsx_path, "w") as zout:
            for info, raw in new_items:
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(zi, raw)
        return len(cached)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _pdf_styles():
    ss = getSampleStyleSheet()
    kicker = ParagraphStyle(
        "kicker",
        parent=ss["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11.0,
        textColor=colors.HexColor("#1B365D"),
        spaceAfter=2,
    )
    title = ParagraphStyle(
        "title",
        parent=ss["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=13.5,
        leading=16.5,
        textColor=colors.HexColor("#111827"),
        spaceAfter=4,
    )
    sub = ParagraphStyle(
        "sub",
        parent=ss["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=9.0,
        leading=12.0,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=8,
    )
    h2 = ParagraphStyle(
        "h2",
        parent=ss["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=13.5,
        textColor=colors.HexColor("#1B365D"),
        spaceBefore=8,
        spaceAfter=3,
    )
    body = ParagraphStyle(
        "body",
        parent=ss["Normal"],
        fontName="Helvetica",
        fontSize=9.2,
        leading=12.6,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=5,
    )
    tbl_hdr = ParagraphStyle(
        "tbl_hdr",
        parent=ss["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.2,
        leading=10.5,
        textColor=colors.HexColor("#111827"),
    )
    tbl_cell = ParagraphStyle(
        "tbl_cell",
        parent=ss["Normal"],
        fontName="Helvetica",
        fontSize=8.2,
        leading=10.5,
        textColor=colors.HexColor("#1F2937"),
    )
    return kicker, title, sub, h2, body, tbl_hdr, tbl_cell


def write_directive_pdf(target_dir):
    """Build straits_escrow_directive_2028.pdf via LibreOffice Writer (officepdf.build)."""
    kicker, title, sub, h2, body, tbl_hdr, tbl_cell = _pdf_styles()

    meta_rows = [
        [Paragraph("<b>Directive Reference</b>", tbl_hdr), Paragraph(WD.DIRECTIVE_ID, tbl_cell),
         Paragraph("<b>Issue Date</b>", tbl_hdr), Paragraph("16 December 2027", tbl_cell)],
        [Paragraph("<b>Issuing Authority</b>", tbl_hdr), Paragraph("Board Risk Committee, Straits Interbank Clearing Pte. Ltd.", tbl_cell),
         Paragraph("<b>As-Of Cutoff</b>", tbl_hdr), Paragraph("31 December 2027", tbl_cell)],
        [Paragraph("<b>Approving Officers</b>", tbl_hdr), Paragraph(f"{WD.PEOPLE['chair']} (Chair) and {WD.PEOPLE['cro']} (CRO)", tbl_cell),
         Paragraph("<b>Supervisory Filing</b>", tbl_hdr), Paragraph("Monetary Authority of Singapore (MAS)", tbl_cell)],
        [Paragraph("<b>Operational Signatories</b>", tbl_hdr),
         Paragraph(f"{WD.PEOPLE['ops']}, {WD.PEOPLE['analyst']}, {WD.PEOPLE['treasury']}", tbl_cell),
         Paragraph("<b>Evaluation Horizon</b>", tbl_hdr), Paragraph("Calendar Year 2028 (SGD M)", tbl_cell)],
    ]
    meta_tbl = Table(meta_rows, colWidths=[112, 162, 96, 122])

    corr_rows = [[
        Paragraph("<b>Corridor Code</b>", tbl_hdr),
        Paragraph("<b>Functional Clearing Rail</b>", tbl_hdr),
        Paragraph("<b>Evaluation Status</b>", tbl_hdr),
    ]]
    for cid in C.CORRIDORS:
        corr_rows.append([
            Paragraph(cid, tbl_cell),
            Paragraph(WD.CORRIDOR_META[cid], tbl_cell),
            Paragraph("Active (2028 Escrow Review)", tbl_cell),
        ])
    corr_tbl = Table(corr_rows, colWidths=[115, 245, 132])

    story = [
        Paragraph("STRAITS INTERBANK CLEARING PTE. LTD. | MARINA BAY, SINGAPORE", kicker),
        Paragraph(f"Board Risk Escrow Directive {WD.DIRECTIVE_ID}", title),
        Paragraph("2028 Mandatory Remediation Escrow Designation Framework for Active Singapore Payment Corridors", sub),
        meta_tbl,
        Spacer(1, 6),
        Paragraph("1. Purpose, Assessment Window, and Record Scope", h2),
        Paragraph(
            "<b>1.1 Purpose.</b> This directive sets the binding scope, threshold, and reporting conventions for "
            "the calendar year 2028 Mandatory Remediation Escrow assessment across all nine active Singapore "
            "interbank payment corridors operated by Straits Interbank Clearing Pte. Ltd.",
            body,
        ),
        Paragraph(f"<b>1.2 Assessment Window and Units.</b> {DIRECTIVE_CLAUSES['window']}", body),
        Paragraph(f"<b>1.3 Active Records and Deduplication.</b> {DIRECTIVE_CLAUSES['hygiene']}", body),
        Paragraph(f"<b>1.4 Operating Schedules Outside Anomaly Scope.</b> {DIRECTIVE_CLAUSES['perimeter']}", body),
        KeepTogether([
            Paragraph("Active Functional Payment Corridors Under Review", h2),
            corr_tbl,
        ]),
        Paragraph("2. Escrow Designation Threshold and Precision", h2),
        Paragraph(f"<b>2.1 Binding Designation Rule.</b> {DIRECTIVE_CLAUSES['threshold']}", body),
        Paragraph(f"<b>2.2 Threshold Comparison and Display Precision.</b> {DIRECTIVE_CLAUSES['precision']}", body),
        Paragraph("3. Disjoint Unauthorized Anomaly Loss Streams", h2),
        Paragraph(f"<b>3.1 Stream 1: Unauthorized Payment Disputes and Off-Rail Settlement Write-Offs.</b> {DIRECTIVE_CLAUSES['stream1']}", body),
        Paragraph(f"<b>3.2 Stream 2: Velocity-Rule Evasion and Excess Sub-Threshold Split Outflows.</b> {DIRECTIVE_CLAUSES['stream2']}", body),
        Paragraph(f"<b>3.3 Stream 3: Corporate Treasury Credential Account Takeover.</b> {DIRECTIVE_CLAUSES['stream3']}", body),
        Paragraph("4. Supervisory Attestation and Required Deliverables", h2),
        Paragraph(f"<b>4.1 Record Grounding and Documentation.</b> {DIRECTIVE_CLAUSES['validation']}", body),
        Paragraph(f"<b>4.2 Required Deliverables.</b> {DIRECTIVE_CLAUSES['deliverables']}", body),
        Spacer(1, 8),
        Paragraph(
            f"<b>Authorised by:</b> {WD.PEOPLE['chair']} (Chair, Board Risk Committee) and {WD.PEOPLE['cro']} "
            f"(Chief Risk Officer). <b>Acknowledged for Operational Execution:</b> {WD.PEOPLE['ops']} "
            f"(Head of Clearing Operations), {WD.PEOPLE['analyst']} (Head of Payment Risk Analytics), and "
            f"{WD.PEOPLE['treasury']} (Corporate Treasury Control Lead).",
            body,
        ),
    ]

    out_path = os.path.join(target_dir, WD.FILES["directive_pdf"])
    O.build(
        out_path,
        story,
        title=f"Board Risk Escrow Directive {WD.DIRECTIVE_ID}",
        author=WD.PEOPLE["chair"],
        subject="2028 Mandatory Remediation Escrow Designation Framework",
        footer=f"Straits Interbank Clearing Pte. Ltd. | Directive {WD.DIRECTIVE_ID} | Confidential Supervisory",
        created=WD.PDF_CREATED,
        modified=WD.PDF_MODIFIED,
        header=f"{WD.ORG} | {WD.DIRECTIVE_ID}",
        page_of=True,
    )
    return out_path


def write_schedule_xlsx(target_dir):
    """Build corridor_operating_schedule_2028.xlsx (clean single-version 2028 operating plan,
    carrying ONLY routine operating volume, scheduled velocity k, and FIDO2 effective date).
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Corridor_Schedule_2028"

    navy = "1B365D"
    light_bg = "EEF3F8"
    zebra = "F8FAFC"
    border_clr = "CBD5E1"

    f_title = Font(name="Calibri", bold=True, size=13, color=navy)
    f_sub = Font(name="Calibri", italic=True, size=9.5, color="4B5563")
    f_hdr = Font(name="Calibri", bold=True, size=9.5, color="FFFFFF")
    f_body = Font(name="Calibri", size=9.5, color="1F2937")
    f_bold = Font(name="Calibri", bold=True, size=9.5, color="111827")

    fill_hdr = PatternFill("solid", fgColor=navy)
    fill_tot = PatternFill("solid", fgColor=light_bg)
    fill_zeb = PatternFill("solid", fgColor=zebra)
    thin = Side(style="thin", color=border_clr)
    med = Side(style="medium", color=navy)
    dbl = Side(style="double", color=navy)
    b_row = Border(bottom=thin)
    b_tot = Border(top=med, bottom=dbl)

    ws["A1"] = "Straits Interbank Clearing Pte. Ltd. - 2028 Corridor Operating Schedule"
    ws["A1"].font = f_title
    ws["A2"] = f"Approved Operating Plan under Board Risk Escrow Directive {WD.DIRECTIVE_ID} (Effective 1 January 2028)"
    ws["A2"].font = f_sub

    headers = [
        "corridor_id",
        "corridor_name",
        "projected_2028_cleared_vol_sgd_b",
        "scheduled_2028_velocity_rule_k",
        "fido2_policy_effective_date",
    ]
    ws.row_dimensions[4].height = 28
    for j, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=j, value=h)
        c.font = f_hdr
        c.fill = fill_hdr
        c.alignment = Alignment(horizontal="left" if j <= 2 else "right", vertical="center", wrap_text=True)

    for idx, cid in enumerate(C.CORRIDORS):
        r = 5 + idx
        vals = [
            cid,
            WD.CORRIDOR_META[cid],
            float(C.VOL_2028_B[idx]),
            float(C.S2_K_2028[idx]),
            "2027-01-01",
        ]
        fmts = [None, None, "0.0", "0.0", None]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=j, value=v)
            c.font = f_body
            c.border = b_row
            if idx % 2 == 1:
                c.fill = fill_zeb
            if fmts[j - 1]:
                c.number_format = fmts[j - 1]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left" if j <= 2 else "center", vertical="center")

    # Summary row with live Excel formulas
    tot_r = 5 + C.N_CORR
    ws.cell(row=tot_r, column=1, value="TOTAL_OR_MEAN").font = f_bold
    ws.cell(row=tot_r, column=2, value="All Nine Active Singapore Corridors").font = f_bold
    c_vol = ws.cell(row=tot_r, column=3, value=f"=SUM(C5:C{tot_r - 1})")
    c_vol.number_format = "0.0"
    c_k = ws.cell(row=tot_r, column=4, value=f"=AVERAGE(D5:D{tot_r - 1})")
    c_k.number_format = "0.00"
    c_dt = ws.cell(row=tot_r, column=5, value="2027-01-01")
    for j in range(1, 6):
        c = ws.cell(row=tot_r, column=j)
        c.font = f_bold
        c.fill = fill_tot
        c.border = b_tot
        if j <= 2:
            c.alignment = Alignment(horizontal="left", vertical="center")
        elif j in (3, 4):
            c.alignment = Alignment(horizontal="right", vertical="center")
        else:
            c.alignment = Alignment(horizontal="center", vertical="center")

    widths = [18, 36, 30, 28, 26]
    for j, w_col in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w_col
    ws.freeze_panes = "A5"
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    # Tab 2: Governance_Notes (concise institutional reference, zero glossary or column definitions)
    ws2 = wb.create_sheet("Governance_Notes")
    ws2["A1"] = "2028 Corridor Operating Schedule - Governance Reference"
    ws2["A1"].font = f_title
    ws2["A2"] = f"{WD.ORG} | Marina Bay, Singapore"
    ws2["A2"].font = f_sub

    ws2.row_dimensions[4].height = 24
    for j, h in enumerate(["Governance Item", "Approved Record"], 1):
        c = ws2.cell(row=4, column=j, value=h)
        c.font = f_hdr
        c.fill = fill_hdr
        c.alignment = Alignment(horizontal="left", vertical="center")

    gov_rows = [
        ("Governing Directive", f"Board Risk Escrow Directive {WD.DIRECTIVE_ID} (issued 16 December 2027)"),
        ("Schedule Owner", f"{WD.PEOPLE['ops']}, Head of Clearing Operations"),
        ("Risk Sign-Off", f"{WD.PEOPLE['cro']}, Chief Risk Officer (22 December 2027)"),
        ("Planning Window", "Calendar Year 2028 (1 January 2028 through 31 December 2028)"),
        ("Historical Archive Cutoff", "Closed operational records through 31 December 2027"),
        ("Currency & Scale Convention", "Cleared volumes in SGD billions; 1 bps on SGD 1.0 B equals SGD 0.10 M"),
        ("Escrow Threshold", "SGD 20.00 M annual projected unmitigated unauthorized anomaly loss (uncapped)"),
    ]
    for idx, (k, v) in enumerate(gov_rows):
        r = 5 + idx
        c1 = ws2.cell(row=r, column=1, value=k)
        c2 = ws2.cell(row=r, column=2, value=v)
        c1.font = f_bold
        c2.font = f_body
        c1.border = b_row
        c2.border = b_row
        if idx % 2 == 1:
            c1.fill = fill_zeb
            c2.fill = fill_zeb
        c1.alignment = Alignment(horizontal="left", vertical="center")
        c2.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    ws2.column_dimensions["A"].width = 28
    ws2.column_dimensions["B"].width = 76
    ws2.freeze_panes = "A5"

    out_path = os.path.join(target_dir, WD.FILES["schedule_xlsx"])
    wb.save(out_path)
    inject_calc_cached_values(out_path)
    return out_path


def write_all(target_dir, w=None):
    p_pdf = write_directive_pdf(target_dir)
    p_xlsx = write_schedule_xlsx(target_dir)
    return [p_pdf, p_xlsx]


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    print(write_all(out))
