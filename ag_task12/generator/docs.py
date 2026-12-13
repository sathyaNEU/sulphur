#!/usr/bin/env python3
"""Governing and context documents for ag_task12 architecture 9: the portfolio sale term sheet (PDF, the issuing
office's Writer export), the seller's 2025 alert pilot readout (DOCX) and the data room Q&A thread (TXT). The term sheet
pins what each FY2028 figure is, never how to estimate it."""
import datetime as dt
import os

import docx
from docx.shared import Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

import world  # noqa: F401  (sets the writer path)
import core
import officepdf
import postprocess
import sim

NAVY = colors.HexColor("#123B5C")
INK = colors.HexColor("#1A202C")
GREY = colors.HexColor("#4A5568")


def build_term_sheet(out_dir):
    path = os.path.join(out_dir, world.TERM_SHEET)
    created, modified, author = world.CONTAINER_STAMPS[world.TERM_SHEET]
    st_t = ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=13.5, spaceAfter=3, textColor=NAVY)
    st_s = ParagraphStyle("S", fontName="Helvetica", fontSize=8.6, spaceAfter=8, textColor=GREY)
    st_h = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=10, spaceBefore=8, spaceAfter=3, textColor=NAVY)
    st_b = ParagraphStyle("B", fontName="Helvetica", fontSize=8.9, spaceAfter=4.2, textColor=INK)

    sched_a = [["Lot", "Lot name", "Primary state", "FY2028 contribution before credit loss (AUD M)"]]
    for l in sim.LOTS:
        sched_a.append(["Lot %s" % l[1], sim.LOT_NAMES[l], sim.LOT_STATE[l], "%.2f" % core.C_LOT[l]])
    sched_b = [["Series", "FY2027 (9 months to March, annualised)", "FY2028 assumption"],
               ["Real GDP growth (%)", "%.1f" % sim.GDP[2027], "%.1f" % sim.GDP_FY28],
               ["Change in cash rate target over the year (pp)", "%.2f" % sim.CASH_CHG[2027], "%.2f" % sim.CASH_CHG_FY28],
               ["Trade-weighted index, financial-year average", "%.1f" % sim.TWI[2027], "%.1f" % sim.TWI_FY28]]

    P = Paragraph
    story = [
        P("CORALHAVEN BUSINESS FINANCE CORPORATION: NORDBRANDT SME LENDING PORTFOLIO SALE", st_t),
        P("<b>Internal bid term sheet for the six lots offered by Nordbrandt Bank Australia Limited</b><br/>"
          "Reference CBF/ACQ/27-04 (sale offer NBA/PS/27-04) | Issued 16 April 2027 | Prepared by Steven Brooks, "
          "Head of Portfolio Acquisitions<br/>"
          "For: Coralhaven Board (FY2028 capital allocation round), Credit Risk Committee", st_s),

        P("1. Scope", st_h),
        P("<b>1.1 Lots.</b> Nordbrandt offers its Australian SME secured revolving book in six lots, listed in "
          "Schedule A. A lot comprises every facility on the cut-off loan tape carrying that lot's code.", st_b),
        P("<b>1.2 Cut-off.</b> The data room is drawn as at 31 March 2027. Records dated after the cut-off are not part "
          "of the data room. Completion and transfer of servicing take effect on 1 July 2027.", st_b),
        P("<b>1.3 Year and currency.</b> FY2028 is the financial year from 1 July 2027 to 30 June 2028. All amounts "
          "are in Australian dollars; lot figures are reported in AUD millions.", st_b),

        P("2. Bid rule", st_h),
        P("<b>2.1</b> Coralhaven bids for a lot when the lot's FY2028 expected credit loss is below its FY2028 "
          "contribution before credit loss in Schedule A, and does not bid for it otherwise. Each lot is decided on "
          "its own; Coralhaven may bid for any number of lots, including none or all six.", st_b),
        P("<b>2.2</b> A lot's FY2028 expected credit loss (AUD M) is its FY2028 probability of default times its "
          "FY2028 loss given default times its FY2028 exposure at default, computed at full precision and rounded "
          "only for presentation.", st_b),

        P("3. Definitions", st_h),
        P("<b>3.1 Probability of default.</b> A borrower's FY2028 probability of default is the probability that it "
          "defaults (as the credit review panel records default) at any time in FY2028. A lot's FY2028 probability "
          "of default is the facility-limit-weighted mean of its borrowers' FY2028 probabilities, in percent. "
          "Economic conditions over FY2028 are those in Schedule B.", st_b),
        P("<b>3.2 Hedging after completion.</b> Forward foreign exchange contracts on the register at the cut-off are "
          "novated to Coralhaven and run to their maturity dates. Nordbrandt has written no new forward contracts "
          "for SME borrowers since 30 September 2026, and Coralhaven will not offer hedging to transferred "
          "borrowers during FY2028.", st_b),
        P("<b>3.3 Loss given default.</b> A borrower's loss given default is the shortfall of the net proceeds of "
          "realising its security property below its facility limit (nil when proceeds exceed the limit), as a "
          "share of the limit. A lot's FY2028 loss given default is the facility-limit-weighted mean, in percent. "
          "A borrower that defaults in FY2028 has its property sold by the receiver twelve months after the default "
          "month, defaults falling evenly across the twelve months of FY2028. Net proceeds are the gross sale price "
          "less realisation costs of 3.5 percent of the price plus AUD 15,000. No valuation will be ordered on any "
          "property before completion. Commercial property market conditions to June 2029 follow the capital value "
          "index projection in Schedule B.", st_b),
        P("<b>3.4 Exposure at default.</b> A borrower's exposure at default is its drawn balance at the cut-off plus "
          "the further drawdown expected between the cut-off and default, never above its facility limit. A lot's "
          "FY2028 exposure at default is the sum over its facilities, in AUD millions.", st_b),
        P("<b>3.5 LedgerLink.</b> Borrowers' consents to share accounting data through LedgerLink are given to "
          "Nordbrandt and lapse at completion. They will not be renewed in FY2028, and no LedgerLink data will reach "
          "any Coralhaven system during FY2028.", st_b),

        P("4. Records", st_h),
        P("<b>4.1</b> A record counts when its status is FINAL, SETTLED, OUTSTANDING, SOLD, PENDING_SALE, ACTIVE, "
          "ENDED or PERFORMING. Rows marked VOID_SUPERSEDED, VOID_REVERSED, VOID_WITHDRAWN or CANCELLED do not count. "
          "A record identifier that appears more than once is one record. Dates appear in ISO or day/month/year "
          "form; amounts may carry an AUD prefix and thousands separators.", st_b),
        P("<b>4.2</b> The trade settlement statistics for FY2027 run from 1 July 2026 to the cut-off. The cut-off "
          "loan tape carries each borrower's latest reported annual revenue: the FY2026 review where one exists, "
          "otherwise the figure given at onboarding.", st_b),

        KeepTogether([P("Schedule A. Lots and FY2028 contribution before credit loss", st_h),
                      P("Contribution is net interest and fee income less cost to serve and the capital charge, as "
                        "priced by Coralhaven Treasury and Pricing for FY2028.", st_b),
                      Table(sched_a, colWidths=[40, 210, 70, 170])]),
        KeepTogether([P("Schedule B. FY2028 economic conditions", st_h),
                      Table(sched_b, colWidths=[200, 160, 110]),
                      Spacer(1, 4),
                      P("Commercial property capital values by property type and state follow "
                        "cre_index_projection_2027q2_2029q2.csv (June 2027 quarter to June 2029 quarter), continuing "
                        "cre_capital_value_index_quarterly.csv.", st_b)]),
        Spacer(1, 6),
        P("Issued within Coralhaven Business Finance Corporation, Sydney, 16 April 2027. Clauses 1, 3.2, 3.5 and 4 "
          "restate Nordbrandt's sale offer NBA/PS/27-04 and its data room rules; the rest is Coralhaven's own "
          "basis for the bid. Not for circulation outside Coralhaven.", st_s),
    ]
    officepdf.build(path=path, story=story, title="Nordbrandt SME Portfolio Sale Term Sheet", author=author,
                    subject="Coralhaven internal bid term sheet: Nordbrandt SME lending portfolio sale",
                    footer="Nordbrandt SME Portfolio Sale | Term sheet NBA/PS/27-04", created=created,
                    modified=modified, header="Commercial in confidence", page_of=True, body_pt=8.9)
    return path


def build_pilot_memo(out_dir, w):
    path = os.path.join(out_dir, world.PILOT_MEMO)
    created, modified, creator, last_by = world.CONTAINER_STAMPS[world.PILOT_MEMO]
    arms = w["B"]["pilot_arm"]
    n_w = int((arms == "WITHHELD").sum())
    n_c = int((arms == "CONTROL").sum())
    d = docx.Document()
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    d.add_heading("LedgerLink alert pilot: readout", level=1)
    d.add_paragraph("Nordbrandt Bank Australia, Business Banking Collections | 14 April 2025 | Angela Jensen")
    d.add_heading("What we tested", level=2)
    d.add_paragraph(
        "From 1 March 2024 to 31 January 2025 the early-warning alerts built from LedgerLink accounting data were "
        "withheld from the Collections Early Intervention Queue (COLLECTIONS_EIQ) for a random half of the borrowers "
        "connected to LedgerLink at 1 March 2024 (the withheld arm, %s borrowers). The other half (the control arm, "
        "%s borrowers) stayed on the usual alert flow. Assignment was by a random draw on borrower number." % (
            "{:,}".format(n_w), "{:,}".format(n_c)))
    d.add_paragraph(
        "The pilot changed what the collections queue received and nothing else. The Limit Review Engine and "
        "Covenant Watch kept receiving LedgerLink data for both arms throughout.")
    d.add_heading("Why", level=2)
    d.add_paragraph(
        "Collections wanted to know whether queue contacts triggered by the alerts earn their cost, before the "
        "FY2026 staffing plan. Relationship managers had questioned the volume of alert-driven calls.")
    d.add_heading("Readout", level=2)
    d.add_paragraph(
        "Early intervention contacts in the withheld arm fell by about two thirds over the pilot months. The arms "
        "were tracked on arrears and default through the pilot and after it; the borrower-level arm list is kept "
        "in the collections pilot assignment extract for anyone who wants to follow either arm further.")
    d.add_heading("Decision", level=2)
    d.add_paragraph(
        "Alerts were restored to the queue for every connected borrower from 1 February 2025. The pilot will not be "
        "repeated.")
    d.save(path)
    postprocess.normalize_docx(path, creator, last_by, created, modified, revision=4, total_time=38,
                               seed=world.SEED, title="LedgerLink alert pilot readout", company=world.SELLER)
    return path


def build_email(out_dir):
    path = os.path.join(out_dir, world.EMAIL)
    body = """From: Steven Brooks <steven.brooks@coralhaven.com.au>
To: Angela Jensen <angela.jensen@nordbrandt.com.au>
Date: Tue, 6 Apr 2027 10:12 AEST
Subject: SME portfolio sale: data room questions (batch 1)

Angela,

Thanks for opening the room on Friday. Three things from our first pass:

1. The trade settlement file has an FY2027 block. Is that a full year?
2. The tape has a revenue column. Which review does it come from?
3. We asked for deposit balances and the complaints log for the relationship plan. Are they coming?

Regards,
Steven Brooks
Head of Portfolio Acquisitions
Coralhaven Business Finance Corporation

------------------------------------------------------------------------
From: Angela Jensen <angela.jensen@nordbrandt.com.au>
To: Steven Brooks <steven.brooks@coralhaven.com.au>
Date: Wed, 7 Apr 2027 16:48 AEST
Subject: RE: SME portfolio sale: data room questions (batch 1)

Steven,

1. No. FY2027 runs from 1 July 2026 to the cut-off, so nine months.
2. The FY2026 annual review where the borrower had one. Borrowers onboarded after June 2026 carry the revenue they gave us at onboarding.
3. Both are up now: monthly deposit balances by lot from July 2019, and the business banking complaints register from July 2025.

Also loaded since Friday: the LedgerLink consent register, the monthly delivery log by platform and consuming system, and the 2024 collections pilot arm list with the readout memo. Duplicate rows in some extracts come from the nightly export job; superseded and reversed rows are left in with their status.

Angela Jensen
Portfolio Sale Data Room Manager
Nordbrandt Bank Australia Limited

------------------------------------------------------------------------
From: Steven Brooks <steven.brooks@coralhaven.com.au>
To: Angela Jensen <angela.jensen@nordbrandt.com.au>
Date: Thu, 15 Apr 2027 09:05 AEST
Subject: RE: SME portfolio sale: data room questions (batch 1)

Angela,

Thanks, that covers what we need for our internal bid paper. Bids will reach you by 14 May, after our board's capital allocation round on 11 May.

Steven
"""
    with open(path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(body)
    return path


def build_all(out_dir, w):
    return [build_term_sheet(out_dir), build_pilot_memo(out_dir, w), build_email(out_dir)]
