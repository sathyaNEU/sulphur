"""The governing documents in target/, exported by a word processor (officepdf.build, LibreOffice Writer): Credit
Risk's allowance policy for home lending, the home-loan product terms and the Collections and Recoveries standard.
Each says what the bank decided (what the measure is, what a default is, how a product works, what a recovery case
carries); none says how a rate or a loss is to be estimated, and none describes the data."""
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

AEDT = dt.timezone(dt.timedelta(hours=11))
AEST = dt.timezone(dt.timedelta(hours=10))
ORG = "Murray Plains Bank"
PEOPLE = {"risk": "Richard Green", "finance": "Melanie Sanchez", "product": "Julia Wilson",
          "collections": "Melissa Stewart"}
FILES = {
    "policy": "ecl_allowance_policy_home_lending.pdf",
    "terms": "home_loan_product_terms.pdf",
    "collections": "collections_and_recoveries_standard.pdf",
}
DEFAULT_RATE = "8"          # per cent a year, core.DEFAULT_RATE
CAP = "24"                  # instalments, core.CAP
IO_YEARS, PI_YEARS = "five", "25"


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


# --------------------------------------------------------------------------- the allowance policy (Credit Risk)
def policy(out):
    body, h1, h2, cell, hdr = _styles()
    layout = [["Column", "Content"],
              ["Book", "The book as recorded on the loan register"],
              ["Repayment type", "Principal and interest, or Interest only"],
              ["Performing balance (AUD)", "Exposure of the line's performing loans at the reporting date"],
              ["Twelve-month default rate (per cent)", "The line's default rate, section 5.2"],
              ["Loss given default (per cent)", "The book's loss given default, section 6"],
              ["Expected credit loss (AUD)", "Performing balance times default rate times loss given default"],
              ["Allowance carried (AUD)", "The book's allowance as recorded by Group Finance before the review"],
              ["Action", "Release, Hold or Top up, section 8"]]
    s = [
        _p(ORG.upper() + " | CREDIT RISK", h2),
        _p("Expected Credit Loss Allowance Policy: Home Lending", h1),
        _p("Reference CR-POL-14 | Approved by the Executive Risk Committee on 18 November 2026 | Applies from the "
           "reporting date of 31 December 2026 | Owner: " + PEOPLE["risk"] + ", Head of Credit Risk", body),
        Spacer(1, 5),
        _p("1. Purpose and scope", h2),
        _p("1.1 This policy sets how the allowance for expected credit losses on home lending is measured and "
           "reviewed at each annual reporting date.", body),
        _p("1.2 It covers the six home-loan books recorded on the loan register: Variable owner-occupier, First "
           "home, Construction and land, Investor, Rural and lifestyle, and the Eastlake legacy book acquired from "
           "Eastlake Building Society in 2017. Business, personal and card lending are covered by their own "
           "policies.", body),
        _p("2. The measure", h2),
        _p("2.1 The allowance for each book is the twelve-month expected credit loss on the book's loans that are "
           "performing at the reporting date. A loan is performing if it is not in default at the reporting date.",
           body),
        _p("2.2 Loans in default at the reporting date are provided case by case by Collections and Recoveries and "
           "are outside this measure. Lending settled after the reporting date is outside this measure.", body),
        _p("3. Default", h2),
        _p("3.1 A loan is in default when three instalments are unmet after any instalments held in advance have "
           "been applied. The servicing system computes days past due on the same basis.", body),
        _p("3.2 A loan that reaches default counts as a default under this policy even where its arrears are later "
           "cleared and the account reinstated.", body),
        _p("4. Exposure", h2),
        _p("4.1 Exposure is the loan's scheduled balance at the reporting date. Payments held in advance are not "
           "deducted.", body),
        _p("5. Schedule lines and formula", h2),
        _p("5.1 The allowance schedule carries one line for each book and repayment type: principal and interest, "
           "and interest only. A loan written on interest-only terms stays in the interest-only line for its whole "
           "life, including after its interest-only period ends.", body),
        _p("5.2 A line's twelve-month default rate is the share of the line's performing balance at the reporting "
           "date that is held by loans reaching default in the twelve months after the reporting date.", body),
        _p("5.3 For each book, expected credit loss is the sum over its lines of performing balance times "
           "twelve-month default rate, multiplied by the book's loss given default.", body),
        _p("6. Loss given default", h2),
        _p("6.1 A book's loss given default is the expected loss on a default of a loan performing at the reporting "
           "date, as a share of the loan's balance at the reporting date, weighted by balance across the book's "
           "performing loans.", body),
        _p("6.2 The loss on a default is nil where the default is reinstated. Otherwise it is the balance, plus "
           "default interest at the rate in the product terms from default to the sale, plus the recovery costs "
           "charged to the case, less the sale proceeds, where the result is positive.", body),
        _p("6.3 The sale proceeds are the price the security fetches at the mortgagee sale, with the dwelling price "
           "indices held at their levels at the reporting date up to the sale. Where a valuation is used, the "
           "security's latest valuation is indexed to the reporting date on the dwelling price index for its "
           "region (metropolitan or regional).", body),
        _p("6.4 Measurement basis. Loss given default is measured security by security. The loss on a default is the "
           "expected shortfall of the price the security would fetch at a mortgagee sale, taken as a distribution "
           "about the security's indexed valuation, against the balance, default interest to the sale and the "
           "recovery costs (6.2 and 6.3), and is nil on the share of defaults that are reinstated (6.2). The "
           "parameters of that distribution, the recovery costs, the time a sale takes and the share of defaults "
           "reinstated are estimated from the bank's own records at each review. Loss rates realised on past "
           "cases, whether by segment or from a fitted model of realised losses, are evidence for those "
           "parameters and are not themselves carried to the performing book.", body),
        _p("7. Forward-looking information", h2),
        _p("7.1 No economic forecast has been approved for 2027. The twelve-month measure is therefore taken at "
           "reporting-date settings: the standard variable rate, the dwelling price indices and each customer's "
           "repayment instruction are held at their levels at the reporting date for the twelve months. Instalments "
           "due follow each loan's contract.", body),
        _p("8. Review and tolerance", h2),
        _p("8.1 At each annual reporting date Credit Risk measures each book's expected credit loss and compares it "
           "with the allowance carried for the book.", body),
        _p("8.2 Where a book's expected credit loss is within 20 per cent of the allowance carried, that is between "
           "80 and 120 per cent of the amount carried, the allowance is held. Below 80 per cent the allowance is "
           "released to the expected credit loss; above 120 per cent it is topped up to the expected credit loss. "
           "A figure at exactly 80 or 120 per cent is held. The tolerance applies book by book.", body),
        _p("9. Governance", h2),
        _p("9.1 Group Finance records the allowance carried for each book. Credit Risk prepares the review and the "
           "allowance schedule; the Executive Risk Committee approves the action for each book. The review states "
           "each line's default rate and each book's loss given default with the basis for each.", body),
        Spacer(1, 4),
        _p("Appendix: allowance schedule layout", h2),
        _p("One row per book and repayment type. Loss given default, the allowance carried and the action are the "
           "book's and are shown on each of its rows; expected credit loss is shown for the row.", body),
        _grid(layout, [58, 112], cell, hdr),
        Spacer(1, 6),
        _p("Approved: " + PEOPLE["risk"] + ", Head of Credit Risk, for the Executive Risk Committee.", body),
    ]
    O.build(os.path.join(out, FILES["policy"]), s, title="Expected Credit Loss Allowance Policy: Home Lending",
            author=PEOPLE["risk"], subject="Allowance for expected credit losses on home lending",
            footer="CR-POL-14 | Credit Risk",
            created=dt.datetime(2026, 11, 19, 9, 41, 0, tzinfo=AEDT),
            modified=dt.datetime(2026, 11, 19, 15, 22, 0, tzinfo=AEDT),
            header=ORG + " | Expected Credit Loss Allowance Policy", producer="LibreOffice 25.2")


# ------------------------------------------------------------------------- the product terms (Home Lending)
def terms(out):
    body, h1, h2, cell, hdr = _styles()
    rows = [["Code", "Product", "Repayment", "Payments in advance"],
            ["SVP", "Standard variable", "Principal and interest", "Yes"],
            ["BVP", "Basic variable", "Principal and interest", "No"],
            ["IOP", "Interest only", "Interest only for " + IO_YEARS + " years, then principal and interest", "No"]]
    s = [
        _p(ORG.upper() + " | HOME LENDING", h2),
        _p("Home Loan Product Terms: Key Terms Schedule", h1),
        _p("Reference HL-KTS-09 | Effective 1 July 2026 | Product owner: " + PEOPLE["product"] + ", Head of Home "
           "Lending", body),
        Spacer(1, 5),
        _p("1. Products", h2),
        _grid(rows, [18, 40, 78, 34], cell, hdr),
        Spacer(1, 4),
        _p("1.1 All home loans are charged the bank's standard variable rate. Loans acquired from Eastlake Building "
           "Society are administered on Basic variable terms. The product does not change when a loan's "
           "interest-only period ends.", body),
        _p("2. Instalments", h2),
        _p("2.1 Instalments fall due monthly on the due day set at settlement, the first one month after "
           "settlement, and are collected by direct debit.", body),
        _p("2.2 Principal and interest instalments repay the amount borrowed over " + PI_YEARS + " years at the "
           "standard variable rate and are recalculated whenever the rate changes. Interest-only instalments are "
           "interest at the standard variable rate on the amount borrowed.", body),
        _p("3. Interest-only period", h2),
        _p("3.1 The interest-only period runs for " + IO_YEARS + " years from settlement, to the expiry date in "
           "the loan contract. The instalment falling due in the month of the expiry date is the first principal "
           "and interest instalment, set to repay the amount borrowed over " + PI_YEARS + " years at the standard "
           "variable rate then applying.", body),
        _p("4. Payments in advance (Standard variable only)", h2),
        _p("4.1 Any amount received above the instalment due is held as payments in advance. The servicing system "
           "records payments in advance as a number of instalments, to two decimal places.", body),
        _p("4.2 If an instalment due is not received, it is met from payments in advance. Only the part of an "
           "instalment that payments in advance cannot meet is unmet and in arrears.", body),
        _p("4.3 The customer may redraw payments in advance at any time, in part or in full.", body),
        _p("4.4 Payments in advance are held up to " + CAP + " instalments. Any amount received above that is "
           "returned to the customer.", body),
        _p("5. Arrears and default", h2),
        _p("5.1 Arrears are managed under the Collections and Recoveries Standard. A loan with three instalments "
           "unmet is in default.", body),
        _p("5.2 Default interest is charged at " + DEFAULT_RATE + " per cent a year on the balance at default, "
           "monthly, from default until the loan is repaid or the security is sold.", body),
        _p("6. Fees", h2),
        _p("6.1 No establishment, monthly or early repayment fee is charged on these products. Redraws carry no "
           "fee.", body),
        Spacer(1, 6),
        _p("Issued by " + PEOPLE["product"] + ", Head of Home Lending.", body),
    ]
    O.build(os.path.join(out, FILES["terms"]), s, title="Home Loan Product Terms: Key Terms Schedule",
            author=PEOPLE["product"], subject="Home loan key terms", footer="HL-KTS-09 | Home Lending",
            created=dt.datetime(2026, 6, 15, 11, 3, 0, tzinfo=AEST),
            modified=dt.datetime(2026, 6, 24, 16, 48, 0, tzinfo=AEST),
            header=ORG + " | Home Loan Product Terms", producer="LibreOffice 25.2")


# -------------------------------------------------------------- the collections standard (Collections and Recoveries)
def collections(out):
    body, h1, h2, cell, hdr = _styles()
    bands = [["Band", "Unmet instalments"], ["0", "None"], ["1-30", "More than none, up to one"],
             ["31-60", "More than one, up to two"], ["61-90", "More than two, under three"],
             ["90+", "Three or more (default)"]]
    s = [
        _p(ORG.upper() + " | COLLECTIONS AND RECOVERIES", h2),
        _p("Collections and Recoveries Standard: Home Lending", h1),
        _p("Reference CRS-HL-03 | Issued 3 March 2025 | Owner: " + PEOPLE["collections"] + ", Head of Collections "
           "and Recoveries", body),
        Spacer(1, 5),
        _p("1. Scope", h2),
        _p("1.1 This standard applies to home loans with unmet instalments and to home loans in default.", body),
        _p("2. Arrears", h2),
        _p("2.1 An instalment, or the part of one, that is unmet after payments in advance have been applied is in "
           "arrears. The servicing system reports arrears as the unmet instalments at the instalment due, and days "
           "past due in the bands below.", body),
        _grid(bands, [30, 80], cell, hdr),
        Spacer(1, 4),
        _p("2.2 A customer who resumes repayments while in arrears pays, under an arrangement, the instalment due "
           "plus half an instalment each month until the arrears are cleared. Payments in advance are not built "
           "while arrears are outstanding.", body),
        _p("3. Default and transfer", h2),
        _p("3.1 When three instalments are unmet the loan is in default. It is transferred from servicing to "
           "Collections and Recoveries at the month end, and a recovery case is opened for the balance.", body),
        _p("4. Resolution", h2),
        _p("4.1 A defaulted account is reinstated where the customer clears the arrears under an arrangement agreed "
           "with Collections; a reinstated account stays with Collections until it is discharged.", body),
        _p("4.2 Otherwise the bank takes possession of the security and sells it as mortgagee. A mortgagee sale is "
           "settled, or the residual written off, by the thirtieth month after default.", body),
        _p("5. Charges and proceeds", h2),
        _p("5.1 Default interest is charged to the case monthly at the rate in the product terms, from default to "
           "the settlement of a sale.", body),
        _p("5.2 Recovery costs (valuation and inspection, legal, marketing and auction, the selling agent's "
           "commission and final costs) are charged to the case as invoiced.", body),
        _p("5.3 Sale proceeds are applied to the case. Any shortfall is written off; any surplus is remitted to the "
           "mortgagor.", body),
        _p("6. Records", h2),
        _p("6.1 Every case and every posting to it is recorded in the collections and recoveries system.", body),
        Spacer(1, 6),
        _p("Issued by " + PEOPLE["collections"] + ", Head of Collections and Recoveries.", body),
    ]
    O.build(os.path.join(out, FILES["collections"]), s, title="Collections and Recoveries Standard: Home Lending",
            author=PEOPLE["collections"], subject="Arrears, default and recovery of home loans",
            footer="CRS-HL-03 | Collections and Recoveries",
            created=dt.datetime(2025, 3, 3, 9, 36, 0, tzinfo=AEDT),
            modified=dt.datetime(2025, 3, 3, 14, 7, 0, tzinfo=AEDT),
            header=ORG + " | Collections and Recoveries Standard", producer="LibreOffice 24.8")


def write_all(out):
    policy(out)
    terms(out)
    collections(out)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    write_all(out)
