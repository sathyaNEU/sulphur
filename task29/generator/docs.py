"""The governing documents in target/, exported by a word processor (officepdf.build, LibreOffice Writer): the
Lending Standard 2027, the Risk Appetite Statement 2027, the Credit Policy 2024 with the Credit Hub procedure, the
Income Verification Standard, the Fraud Operations Procedure and the Starter Loan product sheet. Each says what the
organisation decided (who is approved, what counts, which test, what a line means); none says how a rate is
estimated."""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import officepdf as O  # noqa: E402

CT = dt.timezone(dt.timedelta(hours=-6))
AT = dt.timezone(dt.timedelta(hours=-4))
ORG = "Northmere Financial"
PEOPLE = {"cro": "Rhonda Castillo", "policy": "Katie Phelps", "hub": "John Coleman", "fraud": "Chelsea Jackson",
          "analyst": "Brian Glover"}
FILES = {
    "standard": "lending_standard_2027.pdf",
    "ras": "risk_appetite_statement_2027.pdf",
    "policy": "credit_policy_2024.pdf",
    "ivs": "income_verification_standard.pdf",
    "fraud": "fraud_operations_procedure.pdf",
    "starter": "starter_loan_product_sheet.pdf",
}
LINES = [("Branch", "6.00", "7.25"), ("Online", "3.25", "4.00"), ("Broker", "3.25", "4.00"),
         ("Comparison site", "4.50", "5.00"), ("Motor dealer", "3.25", "3.75"), ("Retail partner", "5.00", "5.50")]


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.9, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.4,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.4,
                        spaceBefore=8, spaceAfter=3, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.6)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.6, leading=10.6)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def _p(text, style):
    return Paragraph(text, style)


# ------------------------------------------------------------------------------------------ Lending Standard 2027
def standard(out):
    body, h1, h2, cell, hdr = _styles()
    s = [
        _p(ORG.upper() + " | CREDIT POLICY", h2),
        _p("Lending Standard 2027: Personal Instalment Lending", h1),
        _p("Reference CP-LS-2027 | Approved by the Board Risk Committee on 9 December 2026 | Effective for new "
           "lending decided from 1 April 2027 | Owner: " + PEOPLE["policy"] + ", Head of Credit Policy", body),
        Spacer(1, 5),
        _p("1. Purpose and scope", h2),
        _p("1.1 This Standard sets the rules by which " + ORG + " decides applications for personal instalment "
           "loans (CAD 1,000 to CAD 40,000, terms of 12 to 60 months) in all six origination channels: branch, "
           "online, broker, comparison site, motor dealer and retail partner.", body),
        _p("1.2 It replaces sections 2 and 4 of Credit Policy 2024 for every application decided on or after its "
           "effective date. Sections of Credit Policy 2024 not named here continue to apply.", body),
        _p("2. Definitions", h2),
        _p("2.1 <b>Application score</b>: the score the origination system assigns to an application from the "
           "current application scorecard, as a whole number.", body),
        _p("2.2 <b>Monthly debt service</b>: the customer's monthly repayments on all credit, including the "
           "instalment of the loan applied for.", body),
        _p("2.3 <b>Net monthly income as submitted</b>: the figure recorded with the application by whoever "
           "evidenced it. <b>Net monthly income to the Northmere verification basis</b>: the figure the Income "
           "Verification Standard defines, established by " + ORG + " staff.", body),
        _p("3. Decision rules", h2),
        _p("3.1 An application scoring under 560 is declined.", body),
        _p("3.2 An application scoring 620 or more is approved, subject to section 4.", body),
        _p("3.3 An application scoring 560 to 619 is approved, subject to section 4, in the branch, comparison "
           "site, motor dealer and retail partner channels, and declined in the online and broker channels.", body),
        _p("3.4 Applications are no longer referred to the Credit Hubs. Manual underwriting of the 560 to 619 "
           "band, with the Credit Hub's file checks, ends on the effective date, and the Starter Loan is withdrawn "
           "from sale on the same date.", body),
        _p("4. Affordability", h2),
        _p("4.1 Monthly debt service may not exceed 45 per cent of net monthly income. The test is applied at 45 "
           "per cent on income as submitted and again on income to the Northmere verification basis; an "
           "application passes only if both pass. A ratio of exactly 45 per cent passes.", body),
        _p("4.2 From the effective date " + ORG + " establishes income to its verification basis for every "
           "application, whoever introduced it. Introducers continue to submit income as their accredited process "
           "evidences it.", body),
        _p("5. Reporting", h2),
        _p("5.1 Each channel's new lending is reported monthly on the credit default measure of the Risk Appetite "
           "Statement 2027, section 3, against the channel's trigger and limit in section 4 of that Statement.", body),
        _p("6. Assessment before the effective date", h2),
        _p("6.1 Before the effective date the Credit Risk Committee assesses, channel by channel, the 12-month "
           "credit default rate of the lending this Standard will book, against the Risk Appetite Statement 2027.",
           body),
        _p("6.2 The Standard's effect is assessed on the reference applications, each re-decided as this Standard "
           "would decide it. The reference applications are the first applications received from 1 January 2024 "
           "to 30 November 2025 in the six channels; an application closed as a repeat under Credit Policy 2024, "
           "section 2.4, is not a first application. The rate is the Risk Appetite Statement's credit default rate "
           "of the reference applications this Standard approves, by channel.", body),
        _p("6.3 The assessment states each channel's rate and its position against the channel's trigger and "
           "limit.", body),
        Spacer(1, 6),
        _p("Approved: " + PEOPLE["policy"] + ", Head of Credit Policy, for the Board Risk Committee.", body),
    ]
    O.build(os.path.join(out, FILES["standard"]), s, title="Lending Standard 2027", author=PEOPLE["policy"],
            subject="Personal instalment lending decision rules", footer="CP-LS-2027 | Credit Policy",
            created=dt.datetime(2026, 12, 9, 16, 41, 0, tzinfo=CT),
            modified=dt.datetime(2026, 12, 9, 16, 41, 0, tzinfo=CT),
            header=ORG + " | Lending Standard 2027", producer="LibreOffice 24.2")


# ---------------------------------------------------------------------------------- Risk Appetite Statement 2027
def ras(out):
    body, h1, h2, cell, hdr = _styles()
    rows = [["Channel", "Trigger (per cent)", "Limit (per cent)"]] + [list(r) for r in LINES]
    s = [
        _p(ORG.upper() + " | ENTERPRISE RISK", h2),
        _p("Risk Appetite Statement 2027: Personal Lending", h1),
        _p("Approved by the Board on 9 December 2026 | Applies to lending booked in 2027 | Owner: " +
           PEOPLE["cro"] + ", Chief Risk Officer", body),
        Spacer(1, 5),
        _p("1. Scope", h2),
        _p("1.1 This Statement sets the Board's appetite for credit risk in personal instalment lending for 2027, "
           "by origination channel. The Credit Risk Committee, chaired by the Chief Risk Officer, monitors it and "
           "reports to the Board Risk Committee.", body),
        _p("2. Appetite", h2),
        _p("2.1 " + ORG + " lends to customers whose income supports the repayment, prices for the credit risk it "
           "accepts and keeps each channel's credit default within the lines below. Losses from fraud are "
           "operational risk and are governed by the Operational Risk Appetite Statement.", body),
        _p("3. The credit default measure", h2),
        _p("3.1 An account is in credit default when it is 90 or more days past due at the close of any of its "
           "first twelve loan months, or is charged off within twelve months of booking. A loan month closes on "
           "each monthly anniversary of the booking date. The credit default rate is the count of accounts in "
           "credit default divided by the count of accounts booked, by channel; each account counts once whatever "
           "its amount.", body),
        _p("3.2 Application fraud is reported under operational risk and is excluded from the credit default rate, "
           "numerator and denominator, whether or not an investigation was opened. The measure counts genuine "
           "accounts only.", body),
        _p("3.3 Recoveries and cures after default do not change an account's status on this measure.", body),
        _p("4. Lines by channel", h2),
        _grid(rows, [60, 45, 45], cell, hdr),
        Spacer(1, 4),
        _p("4.1 A rate at or above the channel's trigger is over trigger, and at or above its limit is over limit. "
           "A rate under the trigger is within appetite.", body),
        _p("4.2 Over trigger: the channel owner brings a remediation plan to the next Credit Risk Committee. Over "
           "limit: new lending in the channel is restricted to the 680 and over score band until the Committee "
           "approves a plan.", body),
        _p("5. Other measures", h2),
        _p("5.1 Concentration, pricing and collections measures are set in the Credit Risk Framework and are not "
           "restated here.", body),
        Spacer(1, 6),
        _p("Signed: " + PEOPLE["cro"] + ", Chief Risk Officer.", body),
    ]
    O.build(os.path.join(out, FILES["ras"]), s, title="Risk Appetite Statement 2027", author=PEOPLE["cro"],
            subject="Personal lending risk appetite", footer="RAS 2027 | Enterprise Risk",
            created=dt.datetime(2026, 12, 9, 17, 5, 0, tzinfo=CT),
            modified=dt.datetime(2026, 12, 9, 17, 5, 0, tzinfo=CT),
            header=ORG + " | Risk Appetite Statement 2027", producer="LibreOffice 24.2")


# ------------------------------------------------------------------------------------ Credit Policy 2024 and the hub
def policy(out):
    body, h1, h2, cell, hdr = _styles()
    hubs = [["Credit Hub", "Provinces", "Channels referred"],
            ["Winnipeg", "ON, MB, SK, AB, BC", "Branch, comparison site, motor dealer, retail partner"],
            ["Moncton", "QC, NB, NS, PE, NL", "Branch, comparison site, motor dealer, retail partner"]]
    s = [
        _p(ORG.upper() + " | CREDIT POLICY", h2),
        _p("Credit Policy 2024: Personal Instalment Lending, with the Credit Hub Procedure", h1),
        _p("Reference CP-2024-01 | Effective 1 January 2024 | Owners: " + PEOPLE["policy"] + " (sections 1 to 3), "
           + PEOPLE["hub"] + ", Credit Hub Operations Manager (section 4)", body),
        Spacer(1, 5),
        _p("1. Scope", h2),
        _p("1.1 Personal instalment loans of CAD 1,000 to CAD 40,000 over 12 to 60 months, originated through "
           "branch, online, broker, comparison site, motor dealer and retail partner channels.", body),
        _p("2. Decision rules", h2),
        _p("2.1 Score bands: an application scoring under 560 is declined; 560 to 619 is the refer band; 620 or "
           "more is approved automatically, subject to 2.2.", body),
        _p("2.2 Affordability: monthly debt service, including the new instalment, may not exceed 45 per cent of "
           "net monthly income as evidenced with the application. An application that fails is declined whatever "
           "its score.", body),
        _p("2.3 Refer band: in the branch, comparison site, motor dealer and retail partner channels an "
           "application in the refer band that passes 2.2 is referred to the Credit Hub for its province (section "
           "4). In the online and broker channels the refer band is declined.", body),
        _p("2.4 Repeat applications: an application from a customer who has another application on file received "
           "in the previous 120 days is logged with its evidence and closed undecided. The earlier application and "
           "its decision stand.", body),
        _p("3. Identity and income evidence", h2),
        _p("3.1 Identity documents are sighted in person by branch staff for branch applications and by the "
           "accredited broker for broker applications. Online, comparison site, motor dealer and retail partner "
           "applications are identified electronically.", body),
        _p("3.2 Income is evidenced with the application: by branch staff for branch applications; by the Credit "
           "Hub's verification team for online applications and for comparison site applications whose site sends "
           "no income figure; and by the introducer for broker, comparison site, motor dealer and retail partner "
           "applications otherwise. The origination system records who evidenced the figure.", body),
        _p("4. Credit Hub procedure", h2),
        _grid(hubs, [30, 45, 95], cell, hdr),
        Spacer(1, 4),
        _p("4.1 Allocation: referrals are allocated in order of arrival to the next underwriter on the Hub's rota. "
           "Underwriters do not choose or swap referrals. The rota is published four-weekly by the workforce "
           "system.", body),
        _p("4.2 Mandatory file checks: before deciding, the underwriter completes the mandatory file checks "
           "(address history, ownership of the account the loan pays into, confirmation of employment, existing "
           + ORG + " exposure and the bureau's insolvency and judgment search). A referral that fails a mandatory "
           "file check is declined, whoever underwrites it.", body),
        _p("4.3 Decision: a referral that passes the file checks is approved or declined on the underwriter's "
           "assessment of the file. The underwriter records the decision in the Hub workflow, which time-stamps "
           "allocation and decision in UTC.", body),
        _p("4.4 Starter Loan: every declined referral is offered the Starter Loan (product sheet SL-1) with no "
           "further assessment. The customer may accept or let the offer lapse.", body),
        Spacer(1, 6),
        _p("Approved: " + PEOPLE["policy"] + ", Head of Credit Policy, and " + PEOPLE["hub"] + ", Credit Hub "
           "Operations Manager.", body),
    ]
    O.build(os.path.join(out, FILES["policy"]), s, title="Credit Policy 2024", author=PEOPLE["policy"],
            subject="Personal instalment lending and the Credit Hub procedure", footer="CP-2024-01 | Credit Policy",
            created=dt.datetime(2023, 12, 14, 11, 48, 0, tzinfo=CT),
            modified=dt.datetime(2023, 12, 14, 11, 48, 0, tzinfo=CT),
            header=ORG + " | Credit Policy 2024", producer="LibreOffice 7.6")


# ------------------------------------------------------------------------------- Income Verification Standard
def ivs(out):
    body, h1, h2, cell, hdr = _styles()
    rows = [["Income type", "Counted on the Northmere basis", "Evidence"],
            ["Salary or wages", "Net pay after tax and payroll deductions, averaged over the last three pay periods",
             "Pay statements, or 90 days of bank statements"],
            ["Self-employment", "Net business income after tax, from the last two years' assessments",
             "Notices of assessment"],
            ["Pensions and benefits", "Regular monthly amount", "Award letter or bank statements"],
            ["Overtime and commission", "Only where guaranteed by contract", "Contract and pay statements"],
            ["Not counted", "One-off bonuses, gross figures, other household members' income, income not received "
             "into the customer's own account", "-"]]
    s = [
        _p(ORG.upper() + " | CREDIT POLICY", h2),
        _p("Income Verification Standard", h1),
        _p("Reference CP-IVS-3 | Version 3, effective 1 March 2022 | Owner: " + PEOPLE["policy"] + ", Head of "
           "Credit Policy", body),
        Spacer(1, 5),
        _p("1. Purpose", h2),
        _p("1.1 This Standard defines net monthly income on the Northmere verification basis, the figure used in "
           "the affordability test when " + ORG + " establishes income itself.", body),
        _p("2. Who verifies to the basis", h2),
        _p("2.1 " + ORG + " staff verify to the basis: branch staff for branch applications and the Credit Hub's "
           "verification team for the applications it evidences.", body),
        _p("2.2 Introducers (brokers, comparison sites, motor dealers and retail partners) evidence income through "
           "their own process, accredited at onboarding (section 4), and submit the figure with the application.",
           body),
        _p("3. What counts", h2),
        _grid(rows, [38, 80, 52], cell, hdr),
        Spacer(1, 4),
        _p("3.1 The figure is monthly: weekly pay is multiplied by 52 and divided by 12; fortnightly by 26 and "
           "divided by 12.", body),
        _p("4. Introducer accreditation", h2),
        _p("4.1 An introducer is accredited when its income process is documented and its staff are trained. "
           "Accreditation is reviewed every two years; the introducer register records each introducer's type, "
           "province, onboarding date and status.", body),
        _p("4.2 The introducer attests that the figure it submits was evidenced by its accredited process.", body),
        Spacer(1, 6),
        _p("Approved: " + PEOPLE["policy"] + ", Head of Credit Policy.", body),
    ]
    O.build(os.path.join(out, FILES["ivs"]), s, title="Income Verification Standard", author=PEOPLE["policy"],
            subject="Net monthly income on the Northmere verification basis", footer="CP-IVS-3 | Credit Policy",
            created=dt.datetime(2022, 2, 22, 15, 10, 0, tzinfo=CT),
            modified=dt.datetime(2022, 2, 22, 15, 10, 0, tzinfo=CT),
            header=ORG + " | Income Verification Standard", producer="LibreOffice 7.2")


# --------------------------------------------------------------------------------- Fraud Operations Procedure
def fraud(out):
    body, h1, h2, cell, hdr = _styles()
    rows = [["Trigger", "Opened when"],
            ["Early default", "An account defaults with fewer than two instalments paid on a loan of CAD 10,000 or "
                              "more"],
            ["Linked applications", "An account defaults and its application is linked to four or more other "
                                    "applications on file through a shared device, phone number, bank account or "
                                    "address"]]
    s = [
        _p(ORG.upper() + " | FINANCIAL CRIME", h2),
        _p("Fraud Operations Procedure: Application Fraud Investigations", h1),
        _p("Reference FC-OPS-07 | Revision 4, effective 1 March 2024 | Owner: " + PEOPLE["fraud"] + ", Fraud "
           "Operations Lead", body),
        Spacer(1, 5),
        _p("1. Application fraud", h2),
        _p("1.1 Application fraud is an application made in a false or borrowed identity, or with details "
           "invented to obtain credit with no intention of repaying it. No instalment plan is completed on such an "
           "account; it reaches default inside the year.", body),
        _p("1.2 Application fraud is an operational risk event, and its losses are reported to Operational Risk.",
           body),
        _p("2. Opening an investigation", h2),
        _grid(rows, [40, 130], cell, hdr),
        Spacer(1, 4),
        _p("2.1 Cases are opened from the servicing system's daily default file. The linked-application count is "
           "the origination system's count at the time of application.", body),
        _p("3. Investigation and outcome", h2),
        _p("3.1 The investigator reviews identity, device, bank and address evidence and contacts the named "
           "customer. A case is closed as confirmed application fraud or as not confirmed.", body),
        _p("3.2 A confirmed account is written off to fraud loss and reported to Operational Risk. A case not "
           "confirmed returns the account to collections.", body),
        _p("4. The investigations register", h2),
        _p("4.1 The register holds one row per case: case reference, account, the date opened, the trigger, the "
           "outcome and the date closed.", body),
        Spacer(1, 6),
        _p("Approved: " + PEOPLE["fraud"] + ", Fraud Operations Lead.", body),
    ]
    O.build(os.path.join(out, FILES["fraud"]), s, title="Fraud Operations Procedure", author=PEOPLE["fraud"],
            subject="Application fraud investigations", footer="FC-OPS-07 | Financial Crime",
            created=dt.datetime(2024, 2, 27, 10, 18, 0, tzinfo=AT),
            modified=dt.datetime(2024, 2, 27, 10, 18, 0, tzinfo=AT),
            header=ORG + " | Fraud Operations Procedure", producer="LibreOffice 7.6")


# ------------------------------------------------------------------------------------- Starter Loan product sheet
def starter(out):
    body, h1, h2, cell, hdr = _styles()
    rows = [["Term", "Starter Loan (SL-1)"],
            ["Who it is offered to", "A customer whose referred application is declined by the Credit Hub"],
            ["Amount", "One fifth of the amount applied for, rounded down to CAD 50, from CAD 500 to CAD 5,000"],
            ["Repayment", "52 weekly instalments, collected by pre-authorised debit"],
            ["Annual rate", "29.90 per cent, fixed"],
            ["Fees", "None; no prepayment charge"],
            ["Assessment", "None beyond the declined application; the offer is valid for 30 days"],
            ["Arrears", "An account two or more weekly instalments behind is passed to collections"],
            ["Graduation", "A customer who repays in full may apply for a standard loan in any channel"]]
    s = [
        _p(ORG.upper() + " | PRODUCT", h2),
        _p("Starter Loan: Product Sheet SL-1", h1),
        _p("Issued 15 June 2023 | Product owner: Consumer Lending | Withdrawn from sale from 1 April 2027 (Lending "
           "Standard 2027, section 3.4)", body),
        Spacer(1, 5),
        _grid(rows, [45, 125], cell, hdr),
        Spacer(1, 6),
        _p("The Starter Loan is booked and serviced on the starter loan ledger, separately from standard instalment "
           "loans.", body),
    ]
    O.build(os.path.join(out, FILES["starter"]), s, title="Starter Loan Product Sheet SL-1", author="Consumer Lending",
            subject="Starter Loan terms", footer="SL-1 | Consumer Lending",
            created=dt.datetime(2026, 12, 11, 9, 37, 0, tzinfo=CT),
            modified=dt.datetime(2026, 12, 11, 9, 37, 0, tzinfo=CT),
            header=ORG + " | Starter Loan", producer="LibreOffice 24.2")


def write_all(out):
    standard(out)
    ras(out)
    policy(out)
    ivs(out)
    fraud(out)
    starter(out)
