#!/usr/bin/env python3
"""CiteAlpha.com — inception to profit. PDF + XLSX. 10 December 2026."""

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, CondPageBreak, Flowable, Frame, KeepTogether,
    NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

PDF = "/Users/navin/AlphaGenAI/docs/research/CiteAlpha_Inception_to_Profit_2026-12-10.pdf"
XLSX = "/Users/navin/AlphaGenAI/docs/research/CiteAlpha_Inception_to_Profit_2026-12-10.xlsx"
FONT = "/System/Library/Fonts/Supplemental"

pdfmetrics.registerFont(TTFont("Georgia", f"{FONT}/Georgia.ttf"))
pdfmetrics.registerFont(TTFont("Georgia-Bold", f"{FONT}/Georgia Bold.ttf"))
pdfmetrics.registerFont(TTFont("Georgia-Italic", f"{FONT}/Georgia Italic.ttf"))
pdfmetrics.registerFont(TTFont("Arial", f"{FONT}/Arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", f"{FONT}/Arial Bold.ttf"))
pdfmetrics.registerFontFamily("Georgia", normal="Georgia", bold="Georgia-Bold", italic="Georgia-Italic")
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")

INK = HexColor("#1c1917")
MUTED = HexColor("#57534e")
RULE = HexColor("#d6d3d1")
HAIR = HexColor("#e7e5e4")
NAVY = HexColor("#1e3a5f")
NAVY_SOFT = HexColor("#e8eef5")
ROW = HexColor("#f5f5f4")
AMBER_BG = HexColor("#fef3c7")
PAGE_W, PAGE_H = A4
LEFT = RIGHT = 16 * mm
CONTENT_W = PAGE_W - LEFT - RIGHT


def S(name, **kw):
    base = dict(fontName="Georgia", textColor=INK, leading=14, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


styles = {
    "kicker": S("kicker", fontName="Arial", fontSize=8, leading=11, textColor=NAVY, spaceAfter=6),
    "cover_title": S("cover_title", fontName="Georgia-Bold", fontSize=26, leading=30, spaceAfter=6),
    "cover_sub": S("cover_sub", fontName="Georgia", fontSize=12, leading=16.5, textColor=MUTED),
    "h1": S("h1", fontName="Georgia-Bold", fontSize=14, leading=18, textColor=NAVY, spaceAfter=6),
    "h2": S("h2", fontName="Georgia-Bold", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=3),
    "body": S("body", fontSize=10, leading=13.6, spaceAfter=7, alignment=TA_JUSTIFY),
    "q": S("q", fontSize=10, leading=13.2, spaceBefore=5, spaceAfter=1),
    "qmeta": S("qmeta", fontName="Arial", fontSize=8, leading=10.6, textColor=MUTED, leftIndent=14, spaceAfter=2),
    "th": S("th", fontName="Arial-Bold", fontSize=7.5, leading=9.5, textColor=white),
    "td": S("td", fontName="Arial", fontSize=7.5, leading=9.5, textColor=INK),
    "td_b": S("td_b", fontName="Arial-Bold", fontSize=7.5, leading=9.5, textColor=INK),
    "meta": S("meta", fontName="Arial", fontSize=9, leading=12),
    "meta_l": S("meta_l", fontName="Arial", fontSize=8, leading=11, textColor=MUTED),
    "caption": S("caption", fontName="Georgia-Italic", fontSize=8, leading=10.5, textColor=MUTED, spaceBefore=2, spaceAfter=8),
    "small": S("small", fontName="Arial", fontSize=8, leading=10.5, textColor=MUTED, spaceAfter=4),
    "callout": S("callout", fontSize=10, leading=13.4),
}


class Bookmark(Flowable):
    def __init__(self, key, title, level=0):
        super().__init__()
        self.key, self.title, self.level = key, title, level
        self.width = self.height = 0

    def draw(self):
        self.canv.bookmarkPage(self.key)
        self.canv.addOutlineEntry(self.title, self.key, self.level, 0)


class HRule(Flowable):
    def __init__(self):
        super().__init__()

    def wrap(self, aw, ah):
        self.width = aw
        self.height = 10
        return aw, 10

    def draw(self):
        self.canv.setStrokeColor(NAVY)
        self.canv.setLineWidth(1.25)
        self.canv.line(0, 8, self.width, 8)


def P(text, style="body"):
    return Paragraph(text, styles[style])


def callout(text, bg=NAVY_SOFT, bar=NAVY):
    t = Table([[Paragraph(text, styles["callout"])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBEFORE", (0, 0), (0, -1), 3, bar),
    ]))
    return KeepTogether([t, Spacer(1, 8)])


def section(key, title):
    block = KeepTogether([Bookmark(key, title, 0), P(title, "h1")])
    block.keepWithNext = True
    return [CondPageBreak(32 * mm), block]


def h2(title):
    b = KeepTogether([P(title, "h2")])
    b.keepWithNext = True
    return b


def question(qid, text, closed, blocks, known=None):
    head = Paragraph(f"<b>{qid}.</b>  {text}", styles["q"])
    head.keepWithNext = True
    meta = f"<b>Closed when.</b> {closed}   <b>Blocks.</b> {blocks}"
    if known:
        meta += f"<br/><b>Already in hand.</b> {known}"
    build = BUILD.get(qid)
    if build:
        meta += f"<br/><b>In the product.</b> {build[0]}. {build[1]}"
    return KeepTogether([head, Paragraph(meta, styles["qmeta"])])


def data_table(headers, rows, widths):
    head = [Paragraph(h, styles["th"]) for h in headers]
    body = [[Paragraph(str(c), styles["td_b"] if i == 0 else styles["td"]) for i, c in enumerate(r)] for r in rows]
    t = Table([head] + body, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("GRID", (0, 0), (-1, -1), 0.25, RULE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, ROW]),
    ]))
    return t


def header_footer(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setFillColor(NAVY)
        canvas.rect(0, PAGE_H - 8 * mm, PAGE_W, 8 * mm, fill=1, stroke=0)
        canvas.setFillColor(white)
        canvas.setFont("Arial", 8)
        canvas.drawString(LEFT, PAGE_H - 5.3 * mm, "CiteAlpha  ·  citealpha.com")
        canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 5.3 * mm, "Inception to profit  ·  10 December 2026")
        canvas.setFillColor(MUTED)
        canvas.setFont("Arial", 8)
        canvas.drawString(LEFT, 7.5 * mm, "Ocotillo Innovation Private Limited  ·  Internal  ·  Not legal advice")
        canvas.drawRightString(PAGE_W - RIGHT, 7.5 * mm, str(doc.page))
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.3)
        canvas.line(LEFT, 11.5 * mm, PAGE_W - RIGHT, 11.5 * mm)
    canvas.restoreState()


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_H - 26 * mm, PAGE_W, 26 * mm, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Arial", 9)
    canvas.drawString(LEFT, PAGE_H - 11 * mm, "CITEALPHA.COM")
    canvas.setFont("Arial", 8)
    canvas.drawString(LEFT, PAGE_H - 17 * mm, "Guidance Credibility Index  ·  India institutional")
    canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 14 * mm, "Internal")
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, PAGE_W, 14 * mm, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Arial", 8)
    canvas.drawString(LEFT, 6 * mm, "Ocotillo Innovation Private Limited")
    canvas.drawRightString(PAGE_W - RIGHT, 6 * mm, "10 December 2026")
    canvas.restoreState()


# id, question, closed when, blocks, already known or None
QA = [
    ("A1", "Does Ocotillo control citealpha.com and the mark it invoices under?",
     "A written note names the registrar account, the GSTIN on the invoice, and the result of an India trademark search in classes 9, 35 and 36.",
     "Contracts and the public host.",
     "The product already ships at citealpha.com. Legal entity is Ocotillo Innovation Private Limited. This note did not complete a trademark search."),
    ("A2", "What does a Head of Research hear when they hear “CiteAlpha” once?",
     "Ten buyers in the beachhead have heard the name cold. The majority can repeat “guidance delivered or not,” and none of them think it is a broker tip sheet or a cash-and-GST tool.",
     "Homepage and the first outbound note.", None),
    ("A3", "Is GreenAccount, or any books-and-GST product, inside this company?",
     "A written no. Different buyer, different site, no shared customer data, no shared homepage.",
     "The sales list and the /products page.",
     "Operating finance was scoped as a sister product. It is not a CiteAlpha SKU and is not part of this profit path."),
    ("A4", "Which GCI number is allowed to move, and who may move it?",
     "The rule in force is the index rule: a published number changes only with a ledger row and a same-day changelog entry. A person is named as the one who can refuse a change that skips either.",
     "Any release that touches scoring or a published dossier.", None),
    ("A5", "What coverage milestone must be true before a second product gets people?",
     "A milestone is named: a hand-labeled Sensex count the team will say out loud, or a paid-desk count. Headcount on anything else is capped until then.",
     "Hiring.", None),
    ("A6", "Who is the customer, in one sentence a research head can repeat?",
     "The sentence names an Indian equity desk and the job: see whether management delivered on a stated guidance number, with the filing under the score. It does not say Buy, Hold, or Sell.",
     "Who sales may call.", None),
    ("A7", "What will the company refuse to claim?",
     "A banned list is in the pitch: not a recommendation, not a sentiment score, not a price terminal, not “the whole Sensex is scored” unless it is, not GreenAccount.",
     "Every public sentence next to a number.", None),
]
QB = [
    ("B1", "Show me the last note in which you used management guidance. Where did the number come from, and how long did that take?",
     "A document and a time, from a real week.",
     "Whether the 60-second dossier is the job.", None),
    ("B2", "When a company missed, how did you find out, and what did you cite?",
     "The path: concall, filing, broker note, memory, or a vendor.",
     "Whether Radar is a habit or a brochure.", None),
    ("B3", "How many Indian names does the desk actively cover, and how many of those issue quantified guidance?",
     "Two counts.",
     "Whether Sensex-only is enough for this desk to pay.", None),
    ("B4", "What do you pay today for the terminal, for filings, and for any alt-data or India specialist?",
     "Three numbers or an honest “it’s in the Bloomberg seat.”",
     "The price conversation. List prices are not a substitute.", None),
    ("B5", "Who signs a new research vendor: the analyst, the head of research, or procurement?",
     "A name and a title, and whether a pilot can start without procurement.",
     "The sales cycle in I1.", None),
    ("B6", "If the score cannot say Buy or Hold, does the desk still have a use for it?",
     "A yes, with the use (screen, note citation, IC appendix), or a no.",
     "Whether this buyer is in the beachhead. A no means they wanted a tip sheet.", None),
    ("B7", "What would make you refuse the number in an investment committee?",
     "Their words: missing source, stale date, a name they know is wrong, or a vendor they cannot audit.",
     "The diligence pack.", None),
    ("B8", "Would you cite the page in a published note this month if three names you cover were hand-labeled?",
     "A yes or no, and which three names.",
     "The pilot exit criterion.", None),
    ("B9", "What is already open on the screen when you check guidance: Bloomberg, a broker model, Tijori, Trendlyne, the filing PDF?",
     "The actual stack.",
     "The competitive claim.", None),
    ("B10", "What annual figure would be worth paying for a seat, and for a data feed, if the evidence was good enough?",
     "Two numbers and a signer. “Depends” is not an answer.",
     "J1 and the profit sheet.", None),
    ("B11", "After fifteen conversations, at least eight with the economic buyer in the room, what is the repeated job in their words?",
     "One paragraph in their phrasing.",
     "The homepage. Do not add a SKU before this is written.", None),
    ("B12", "What is the median minutes they spend reconstructing one guidance-versus-actual, from their mouths?",
     "A median and a range.",
     "Whether Rs 45,000 a seat is in the right neighbourhood.", None),
    ("B13", "Who is out, even if they ask for a login?",
     "A list. Expected: retail tip-sheet buyers, desks that need a recommendation, anyone asking for a price forecast, and any books-and-GST buyer.",
     "Qualification.", None),
]
QC = [
    ("C1", "Is the first invoice a Desk seat, or an Enterprise data contract?",
     "One is chosen for the first ten conversations. The internal sequence ranks Data highest on ACV and Desk as the near-term land. The interviews have to confirm which cheque actually moves.",
     "The pilot design.",
     "Illustrative frame, not a quote: Desk Rs 45,000 per seat per year. Enterprise API Rs 25–80 lakh per year. One-Stop Rs 40 lakh to Rs 1.2 crore per year. Source: docs/customer/PRICING.md."),
    ("C2", "Which city, and which ten organisations, are the first conversations?",
     "A named list of PMS, AMC equity desks, or sell-side research teams. Not a purchased database of every SEBI registration.",
     "The founder’s calendar.", None),
    ("C3", "Is Sensex-30 the universe a paying desk will accept for year one?",
     "A yes from at least five economic buyers, or the smallest added set they named (for example ten Nifty names they actually cover).",
     "Labeling capacity.", None),
    ("C4", "Do we sell to issuers and IR in the first year?",
     "The recommended close is no. IR is a later Ledger motion. Land is the research desk.",
     "The outbound list.", None),
    ("C5", "Are Category I and II AIFs in the first list?",
     "The recommended close is no. Most of that book is venture, private equity, and credit, not listed-equity guidance.",
     "TAM slides that treat 1,829 AIFs as desks.",
     "SEBI Annual Report 2025-26: 1,829 AIFs on 31 March 2026, of which Category III was 434."),
    ("C6", "Is a retail subscriber a customer this year?",
     "The close is no, until counsel attests. The plan flag is sebi_retail.",
     "Any checkout or tip-sheet copy.", None),
    ("C7", "Does one champion (the analyst) count as a pilot, or must the head of research be in the kickoff?",
     "A rule. Habit without a signer does not convert.",
     "I2.", None),
]
QD = [
    ("D1", "What is on the screen the hour before this product would be opened?",
     "Named products from B9.",
     "The demo script.", None),
    ("D2", "What does that stack already do well enough that we will not rebuild it?",
     "A written refusal: live prices, news search, broker estimates as a consensus product, a full filings reader that tries to be AlphaSense.",
     "Roadmap arguments.", None),
    ("D3", "Where does that stack fail the guidance job?",
     "Their example: a miss found late, a range that was revised, a number with no source.",
     "The USP. If they cannot name a failure, they are not a buyer this year.", None),
    ("D4", "What happens if a terminal vendor ships an India guidance field that the desk trusts?",
     "A pre-agreed response: the evidence trail and the labeled history are the product, or we stop claiming a workflow seat and sell only the history.",
     "The kill review.", None),
    ("D5", "Which India product is the one a buyer will mention, and what do we say in one sentence?",
     "The sentence distinguishes a filings browser or a sentiment score from a dual-cited delivery record. No competitor is named on the public site.",
     "Sales enablement. Public pages stay free of competitor names.", None),
]
QE = [
    ("E1", "Does any public page show a GCI that is not hand-labeled, dual-cited, and tiered?",
     "The answer in force is no. A row without the guidance citation is pending, not published.",
     "Release.", None),
    ("E2", "Do we publish Buy, Hold, or Sell, or a target price?",
     "The answer is no, unless a SEBI-registered research analyst process is built and counsel has signed it. That is not this plan.",
     "Copy, API fields, and alerts.", None),
    ("E3", "Do we show a price chart, a lead-lag, or a sentiment score on a guest page?",
     "The answer is no.",
     "Any “alpha” demo.", None),
    ("E4", "What is the single screen that, used every week, counts as habit?",
     "One screen. The product rule of thumb is: screener to dossier to a source, in under a minute.",
     "The pilot exit test.", None),
    ("E5", "Is the published number allowed to change without a ledger row and a changelog line?",
     "The answer is no.",
     "Every scoring change.", None),
    ("E6", "What stays someone else’s product?",
     "A list: prices and orders (the terminal), the filing itself (the exchange and the company), the recommendation (the desk or a registered analyst).",
     "Scope creep.", None),
]
QF = [
    ("F1", "How many companies are hand-labeled today, and how many of those are publishable under the index rule?",
     "A count from the product, with the date, split by publishable versus pending a guidance cite.",
     "Any sentence about coverage. Do not use a roadmap number as if it were labeled.", None),
    ("F2", "What is the smallest cohort a paying desk said would be enough to start?",
     "A number from B3 and B8, compared with F1.",
     "Whether the pilot can start or labeling is still the critical path.", None),
    ("F3", "Where does a guidance quote come from, and where does the actual come from?",
     "Each side has a source link, a date, and a span. A company actual is never typed in from memory.",
     "The dossier.", None),
    ("F4", "What happens to a filing the store already has?",
     "The next caller reads the stored text. The network is not hit again for the same document.",
     "Engineering. A second filings client is a defect.", None),
    ("F5", "Who is the reviewer on a published row, and where does the dossier say “Reviewed”?",
     "A person and a date on every published row.",
     "Calling the cohort hand-labeled in a sale.", None),
    ("F6", "Is Nifty in the first paid contract, or a dated milestone after Sensex habit?",
     "A milestone with a labeling budget. “Nifty 500” is not a year-1 promise unless F2 demands those names and the hours exist.",
     "The order form.", None),
    ("F7", "Can a guest and a paying seat see different published numbers for the same company?",
     "The answer is no. Seat tools can be gated. The published level cannot.",
     "Entitlements.", None),
]
QG = [
    ("G1", "If a published GCI is wrong, what is the correction path the same day?",
     "A ledger row, a changelog line with reason, and the dossier showing the new level and the as-of date. The old level is not overwritten.",
     "The incident note to a pilot desk.", None),
    ("G2", "What confidence tier is shown, and below which tier do we refuse a rank?",
     "The tier sits next to the number. No rank below established.",
     "The screener.", None),
    ("G3", "What may an alert say when nothing changed?",
     "That nothing changed. It may not invent a move.",
     "Radar copy.", None),
    ("G4", "Who may export a board pack, and is that export an investment recommendation?",
     "The export is evidence. The contract says the desk reaches its own conclusion.",
     "Ledger sales.", None),
    ("G5", "What is the liability cap before the tenth paying logo?",
     "A contractual cap reviewed by counsel, tied to fees, not to a portfolio loss.",
     "The order form.", None),
    ("G6", "What will another head of research say if one name they know is mis-cited?",
     "A design partner has answered. One bad cite stops new logos until the row is corrected in public.",
     "The kill rule.", None),
]
QH = [
    ("H1", "Does selling or publishing a Guidance Credibility Index require SEBI research-analyst registration?",
     "A written opinion. The product is built as a factual index, not as advice. That construction is not a substitute for the opinion.",
     "The first paid contract and any advertisement of performance.",
     "SEBI Annual Report 2025-26 records 1,826 research analysts on 31 March 2026. The Research Analysts Regulations were amended in 2025. This note does not interpret them."),
    ("H2", "What sentences are prohibited in marketing and in the product?",
     "The list matches the public-copy rule: no Buy, Hold, Sell, target, signal, or alpha. No claim that the cohort is larger than F1.",
     "Site, API descriptions, and sales decks.", None),
    ("H3", "When, if ever, is a retail plan allowed?",
     "Only after the counsel memo the entitlements call sebi_retail. Until then the plan is not offered.",
     "Checkout.", None),
    ("H4", "May a broker put the score next to a recommendation under a white-label badge?",
     "Not in the first year. The pricing sheet parks a broker badge in year 2, and only with the same opinion as H1.",
     "Channel deals.", None),
    ("H5", "Which personal data do we hold, and which DPDP duties apply now versus from May 2027?",
     "A one-page split. Seat names and emails are personal data. Bank statements are not this product. Substantive DPDP duties apply from May 2027; the Rules were notified on 13 November 2025.",
     "The privacy notice.", None),
    ("H6", "Does an API buyer who redistributes GCI need a data licence that states they may not present it as advice?",
     "A clause in the Enterprise order form.",
     "The first data contract.", None),
    ("H7", "Are we advertising performance in a way the IA/RA advertisement code would catch if we were a registered analyst?",
     "Counsel marks the lines that look like performance claims. “Data as of” and a delivery sentence are facts. A backtest sold as a return is not.",
     "Marketing.", None),
    ("H8", "What GST invoice does Ocotillo issue for a Desk or an Enterprise contract?",
     "A sample tax invoice a fund administrator would accept.",
     "The first rupee. Live card checkout is not what makes this true.",
     "In-app Razorpay or Stripe is not wired. A real payment reference is required unless a non-production demo flag is on."),
]
QI = [
    ("I1", "How many pilots, by what date, and who introduces them?",
     "A number. The internal sequence says 8–12 pilot starts among PMS, AIF, and sell-side, 5 seats, 30–60 days. Treat that as the plan’s own target, and replace it if B5 says the cycle is longer.",
     "The quarter’s calendar.", None),
    ("I2", "What may be waived?",
     "The seat fee may be complimentary for 30–60 days. A weekly user, a note that cites a real evidence row, and a head-of-research sign-off on the cohort may not be waived.",
     "Pilot letters. The pricing sheet already states those exit criteria.", None),
    ("I3", "What single fact on the last day of the pilot decides convert or stop?",
     "One test. Recommended: at least three analysts used it weekly, and one note cited a GCI evidence row, and the signer will pay the written seat price.",
     "Whether engineering continues on that logo.", None),
    ("I4", "Is the price on the pilot letter the illustrative Desk price, or a number from B10?",
     "The letter shows a rupee figure. The illustrative Rs 45,000 is a placeholder until B10 replaces it.",
     "J1.", None),
    ("I5", "Who runs the first workshop, and how many hours is it allowed to take?",
     "A person and a cap. The pricing sheet mentions a 2-hour onboarding workshop. If pilots need more than that twice, the dossier is not obvious.",
     "The live bar.", None),
    ("I6", "What do we do when the desk’s names are not in the publishable cohort?",
     "We say so, we name the date those names can be labeled, and we do not show a stand-in score.",
     "Honesty in the pilot. A thin cohort kills the enterprise conversation.", None),
    ("I7", "After the founders’ list is used, what is the next source of heads of research?",
     "A named source: a referral from the first three pilots, or a short list of equity PMS and AMC research heads. A blast to every registered AIF is not an answer.",
     "Post-pilot pipeline.", None),
]
QJ = [
    ("J1", "Is the first paid unit a seat, a desk, or a data contract?",
     "One unit, matching C1.",
     "Billing.", None),
    ("J2", "What is the seat price we will say out loud, and is it still Rs 45,000?",
     "A number written over the illustrative price, or a decision to keep Rs 45,000 until ten B10 answers exist.",
     "The order form.",
     "Rs 45,000 per seat per year, Rs 25–80 lakh Enterprise, and Rs 40 lakh–1.2 crore One-Stop are marked illustrative in PRICING.md. They are not evidence of willingness to pay."),
    ("J3", "Is year-1 prepaid, and is GST extra?",
     "The illustrative frame is annual prepaid, GST extra. Confirm on the sample invoice.",
     "Cash collection.", None),
    ("J4", "What discount can a founder offer without a written ceiling?",
     "A ceiling. The sheet’s multi-year illustration is −10% for two years and −15% for three. Side discounts make the workbook false.",
     "Negotiation.", None),
    ("J5", "When is an Enterprise price allowed to be quoted?",
     "Only when F1 and F2 say the history is deep enough for that buyer’s diligence. A thin index does not support the top of the ACV stack.",
     "The data pitch.", None),
    ("J6", "Who is the invoice addressed to, and which GSTIN?",
     "The fund or the broker entity that signed, matching H8.",
     "The first collection.", None),
]
QK = [
    ("K1", "Which definition of profitable will we manage to?",
     "Three layers: (1) a price is on a pilot letter; (2) a logo’s year-1 contribution is positive after onboarding and support hours; (3) contribution covers the dedicated team for three consecutive months. A pipeline slide is not a definition.",
     "The monthly review. The workbook is the arithmetic.", None),
    ("K2", "What is a fully loaded hour, and how many hours does labeling a name actually take?",
     "Timesheets. The workbook’s hour cost and hours are inputs, not measurements.",
     "Whether Sensex labeling fits the team.", None),
    ("K3", "What share of Desk logos must still be paying in month 12?",
     "A target set before the tenth logo. The business-plan line “convert 30–40% of pilots” is an illustration, not this target, and it is not a result.",
     "Whether new pilots are opened.", None),
    ("K4", "How many Desk logos, at the price in J2, cover the team if no data contract lands?",
     "The workbook cell, rerun with real price and real team cost.",
     "The hiring plan. Seat ARR alone is a large logo count.", None),
    ("K5", "How many Enterprise contracts, at which point in the Rs 25–80 lakh band, cover the team?",
     "The workbook cell. One contract at the bottom of the band does not.",
     "Whether the year is a seat year or a data year.", None),
    ("K6", "Which costs are forbidden before K3 is met?",
     "A list. Recommended: paid acquisition aimed at retail, a Nifty 500 labeling surge, a broker badge, and a second product.",
     "Budget.", None),
    ("K7", "What GCI work stops if people are pulled to another product?",
     "A named sacrifice, accepted under A5. Labeling depth is the default thing that stops, and it is also the thing that makes Enterprise unsellable.",
     "Any GreenAccount or side-build staffing.", None),
    ("K8", "Which churn reason, appearing twice, stops new sales?",
     "A list: a cite the desk does not trust, coverage that misses the names they hold, a score that moved with no changelog, or a pilot that never produced a cited note.",
     "The kill review.", None),
]
QL = [
    ("L1", "Is the scarce hire a labeler who can read a concall, or a seller?",
     "A choice. The sequence says cost sits in extraction and review, not in ads. If F1 is the blocker, the hire is labeling.",
     "The job description.", None),
    ("L2", "What hours are promised when a filing changes a number?",
     "A clock for correcting a published row, matching G1.",
     "The SLA on a Desk contract. Do not promise a terminal’s uptime.", None),
    ("L3", "Who may change a published score, and is that a different person from the one who requested it?",
     "The two-person publication rule is the answer until someone writes a different one.",
     "Production publishing.", None),
    ("L4", "How long is the pilot workshop allowed to be?",
     "The 2-hour cap, tested by someone other than the author.",
     "M1.", None),
    ("L5", "Which decisions are not reversible inside this plan?",
     "Publishing advice, showing synthetic history, and moving a number with no ledger line. Price, city, and Sensex-only are reversible.",
     "Roadmap arguments.", None),
]
QM = [
    ("M1", "Can a head of research who has not met the founder get from the screener to a cited source in under a minute, without a workshop?",
     "Two such people have done it on publishable names.",
     "Calling the Desk live for strangers.", None),
    ("M2", "Does the public page a crawler fetches match the number a logged-in analyst sees, including tier and as-of date?",
     "A check on a publishable dossier.",
     "Any claim that the site is the product.", None),
    ("M3", "Can finance issue a GST invoice and recognise a real payment without a demo flag?",
     "One invoice has been issued against a real reference, or an explicit decision says contracts are invoiced by hand until the gateway exists.",
     "The word “live billing.”", None),
    ("M4", "Are terms, privacy, the SEBI factual note, and a security contact on citealpha.com?",
     "They are on the pages a buyer is sent.",
     "The first order form.", None),
    ("M5", "Has a score change in production been refused because the changelog or the citation was missing?",
     "One dated example, or a test that fails the release.",
     "Trusting the index rule in a sale.", None),
    ("M6", "Can a desk outside its market scope not see another market’s seat tools, while the published India number stays visible?",
     "A passed check. Holdings and chat follow the same scope.",
     "The first multi-market contract. There should not be one until India is the habit.", None),
]
QN = [
    ("N1", "If pilots will not cite a row and will not name a price, do we stop selling and keep labeling?",
     "The pre-committed answer is yes.",
     "The next quarter’s pipeline.", None),
    ("N2", "If a known name is wrong in public and the correction is slow, do we stop new logos?",
     "The pre-committed answer is yes until G1 has happened in public.",
     "Growth.", None),
    ("N3", "If Enterprise buyers say the history is too short, do we stop quoting Enterprise?",
     "The pre-committed answer is yes. The remedy is labeling, not a discount.",
     "K5.", None),
    ("N4", "Who can kill a SKU, and on what date is the first review?",
     "A person and a date. Radar, Sights, and a broker badge are the first candidates to kill if they consume labeling time.",
     "Governance.", None),
    ("N5", "If the company stops, what remains public?",
     "Published levels stay explainable through the ledger and the changelog for as long as the pages stay up. Customer uploads and seat lists are deleted or returned. No synthetic history is backfilled to fill a gap.",
     "Wind-down.", None),
]

SECTIONS = [
    ("qa", "A.  Name, entity, and what CiteAlpha is not",
     "The host is already citealpha.com. These questions stop the brand from meaning a tip sheet, a terminal, or a books product.", QA),
    ("qb", "B.  Inception — what only a desk can answer",
     "B1–B10 are asked in the room. B11–B13 are what the company writes after fifteen conversations. A meeting without a number, a screen, or a refusal is not closed.", QB),
    ("qc", "C.  Segment",
     "The register of intermediaries is not a segment. Equity research desks are.", QC),
    ("qd", "D.  Substitutes",
     "The rival is the terminal and the broker note the desk already has open.", QD),
    ("qe", "E.  Scope locks",
     "These are the index rules. They are not optional for a pilot.", QE),
    ("qf", "F.  Coverage and evidence",
     "A published GCI is a hand-labeled, dual-cited number. Everything else is pending.", QF),
    ("qg", "G.  Trust in the number",
     "The asset is a number a stranger can re-find in a filing. These questions keep it that way.", QG),
    ("qh", "H.  Questions for counsel",
     "This note is not a legal opinion. The product rule is factual delivery, not advice. Counsel still has to say whether that is enough.", QH),
    ("qi", "I.  Pilot",
     "Go-to-market means 8–12 evaluation desks, not a launch.", QI),
    ("qj", "J.  Price",
     "The figures in the pricing sheet are illustrative. They stay placeholders until B10.", QJ),
    ("qk", "K.  What profitable will mean",
     "Manage to contribution, then to the team. The spreadsheet is the arithmetic.", QK),
    ("ql", "L.  Team",
     "The scarce work is reading a concall and standing behind the cite.", QL),
    ("qm", "M.  The bar for a live Desk",
     "Live means a stranger can reach a source, and finance can invoice, without the founder in the room.", QM),
    ("qn", "N.  Kill rules",
     "Write the stops before the next pilot starts.", QN),
]

# Question id -> (Implemented | Partial | Not implemented, evidence from the product).
# Absent ids are not a build: a desk answer, counsel, or a commercial decision.
BUILD = {
    "A1": ("Partial", "citealpha.com is the live host. This note did not confirm the registrar account or an India trademark search."),
    "A3": ("Implemented", "GCI plans do not include FinOps. /products points at finops.citealpha.com. A seat needs finops_granted."),
    "A4": ("Partial", "A published change is an appended ledger row and a changelog entry. No person is named in the product as the one who can refuse a skip."),
    "A6": ("Partial", "Public copy names an Indian equity desk and refuses Buy, Hold, and Sell. A research head has not been asked to repeat it."),
    "A7": ("Partial", "The disclaimer and the product catalog refuse a recommendation, a sentiment score, and a price terminal. There is no separate pitch checklist."),
    "C6": ("Implemented", "A retail registration returns 403 until sebi_retail is attested."),
    "E1": ("Implemented", "A public GCI is hand_labeled only. extracted_verified stays provisional in the engine, shows awaiting_review, and is omitted on the screener and dossier."),
    "E2": ("Implemented", "The product has no Buy, Hold, Sell, or target price."),
    "E3": ("Implemented", "Guest pages do not show a price chart, a lead-lag, or sentiment as GCI. A seat can open experimental analytics behind a label."),
    "E4": ("Partial", "Screener, dossier, and an Open the guidance source header link exist. A stranger has not been timed."),
    "E5": ("Implemented", "The score ledger appends. The changelog page and the dossier link show the move. The old level is not overwritten."),
    "E6": ("Implemented", "Prices, the filing itself, and the recommendation are written as someone else’s product."),
    "F1": ("Partial", "The hand-labeled file holds the Sensex 30 names plus Cipla, HDFC Life, Apollo Hospitals, Trent, ONGC, and Hindalco. This note did not recompute how many of those 36 carry a publishable tier. The catalog says most names stay unscored until both quotes are on file."),
    "F3": ("Implemented", "A scored row needs a source, a quote, and a date on the guidance and on the actual. A missing guidance cite stays out of the score."),
    "F4": ("Implemented", "A filing already in the document store is read from that store. The same URL is not fetched again."),
    "F5": ("Partial", "Dual-cited closed rows receive a default reviewer, analyst:nv, dated 29 September 2026. The dossier says Reviewed as a batch when every scored stamp is that default. New accepts record the accepter. The batch is not a per-row review."),
    "F7": ("Implemented", "A guest and a seat see the same published level. The plan gates tools, not the number."),
    "G1": ("Implemented", "The correction path is a new ledger row and a changelog line."),
    "G2": ("Implemented", "The tier sits next to the number. The screener and the Public Snapshot do not rank below Established."),
    "G3": ("Implemented", "A digest sends a line only when a stored guidance event is in the window. An empty window sends nothing and still advances the cadence."),
    "G4": ("Partial", "A ledger PDF can be produced. The terms do not yet say that export is not a recommendation."),
    "G5": ("Partial", "The terms cap liability at fees paid in the prior three months, or zero on a free pilot. Counsel has not signed a cap for a paying logo."),
    "H2": ("Partial", "Site copy refuses Buy, Hold, Sell, a target, and a signal. Counsel has not marked the list."),
    "H3": ("Implemented", "Retail stays off until the sebi_retail attestation."),
    "H4": ("Partial", "A broker badge endpoint exists and says it is not advice. Enterprise and One-Stop plans include that feature. A year-1 sale is still parked in the pricing sheet."),
    "H5": ("Partial", "The privacy page and privacy@citealpha.com exist. The grievance officer is pending counsel. There is no one-page split of duties now versus May 2027."),
    "H6": ("Implemented", "A quote carries the redistribution clause. It is not signable until redistribution_accepted. The terms say a GCI figure is not advice, a rating, a target, or a Buy, Hold, or Sell."),
    "H8": ("Implemented", "A quote or MSA applies 18 percent GST. A tax invoice is issued only when INTELLENS_GSTIN and the buyer GSTIN are both set. A payment stores a reference a person typed. Checkout stays 403. No payment provider is wired."),
    "I2": ("Partial", "The pilot checklist names a cited note, a two-hour workshop script, and a convert yes or no. The product does not block a conversion that skips them."),
    "I3": ("Partial", "Those three tests are checklist lines. They are not a single gate."),
    "I5": ("Partial", "The checklist includes a 120-minute workshop script. It does not name the person or enforce the cap."),
    "I6": ("Partial", "An unscored name is left out of a holdings figure and is not given a stand-in score. A date when that name will be labeled is not in the product."),
    "L3": ("Implemented", "A label accept refuses the same person for every role, including admin and owner. The published corpus is still the 29 September 2026 batch and is not marked two-person reviewed."),
    "L4": ("Partial", "The checklist includes a 120-minute workshop script. A second person has not been shown to run it."),
    "L5": ("Partial", "Advice, synthetic public history, and a silent score edit are refused in the product. Writing them down as irreversible is this note."),
    "M1": ("Not implemented", "The screens exist, including Open the guidance source. Two people who have not met the founder have not been timed."),
    "M2": ("Partial", "Public pages are prerendered, and the dossier shows the tier and the as-of date. This note did not compare a crawler fetch with a logged-in view."),
    "M3": ("Implemented", "Finance can issue a quote with GST arithmetic and record a payment reference. A tax invoice needs both GSTINs. There is no payment provider."),
    "M4": ("Partial", "Terms, privacy, and the factual note are on the site. The grievance officer is pending counsel. No security contact address is in the legal text."),
    "M5": ("Partial", "Tests refuse a row that skips the citation rule. This note has no dated production example of a refused change."),
    "M6": ("Implemented", "Market scope hides another market’s tools. The published India number stays visible."),
}

FEATURES = [
    ["citealpha.com as the only public host", "Must", "Must", "Must", "Implemented",
     "citealpha.com is the GCI host. FinOps is a doorway to finops.citealpha.com. Desk, Enterprise, and One-Stop do not include FinOps."],
    ["Separate from any books, GST, or payout product", "Must", "Must", "Must", "Implemented",
     "Scores are not cash, GST, or payouts. A GCI plan does not grant FinOps. A seat needs finops_granted."],
    ["Screener of publishable GCI only", "Must", "Must", "Must", "Implemented",
     "A public number is hand_labeled only. extracted_verified stays provisional in the engine and is omitted on the screener and dossier. Ranks stay Established or Deep."],
    ["Tier and “data as of” next to every number", "Must", "Must", "Must", "Implemented",
     "The dossier shows the tier and the as-of date. score_policy computes the tier."],
    ["Dossier: guidance cite and actual cite, under a minute", "Must", "Must", "Must", "Partial",
     "A scored row needs both citations. The header link Open the guidance source opens the first guidance filing. A stranger has not been timed."],
    ["No Buy, Hold, Sell, or target price", "Must", "Must", "Must", "Implemented",
     "The disclaimer and the catalog refuse it. There is no recommendation field."],
    ["No synthetic history and no uncited delta on a public page", "Must", "Must", "Must", "Implemented",
     "Public pages do not use a demo tape. A delta is shown only on a citeable point-in-time series. Experimental analytics stay behind a labeled seat flag."],
    ["SEBI factual note on the surfaces that show a number", "Must", "Must", "Must", "Implemented",
     "The disclaimer says factual research, not advice, and not a SEBI research analyst."],
    ["Guest and paying seat see the same published level", "Must", "Must", "Must", "Implemented",
     "Published scores stay open. The plan gates Filing Search, chat, the Workbench, Analyst, Holdings, and exports."],
    ["Pilot: up to 5 seats, 30–60 days, written exit test", "Must", "Must", "Must", "Implemented",
     "The pilot plan is five seats. An approved evaluation is 30, 45, or 60 days. The checklist includes a cited note and a convert decision."],
    ["Reviewer and review date on every published row", "Must", "Must", "Must", "Implemented",
     "Dual-cited closed rows carry reviewed_by and reviewed_at. The dossier says Reviewed as a batch on 29 September 2026 when every scored stamp is that default. The batch is not a per-row review."],
    ["Score ledger append, changelog the same day", "Must", "Must", "Must", "Implemented",
     "score_ledger appends. /changelog and the dossier link show the move."],
    ["Two-person publication", "Should", "Must", "Must", "Implemented",
     "A label accept refuses the same person for every role, including admin and owner. The published corpus is still the 29 September 2026 batch and is not marked two-person reviewed."],
    ["Market scope so a seat cannot see an unbought market’s tools", "Should", "Must", "Must", "Implemented",
     "Tools follow the markets on the order. The published India number stays visible."],
    ["GST invoice and a real payment reference", "Should", "Must", "Must", "Implemented",
     "A quote or MSA applies 18 percent GST. A tax invoice needs INTELLENS_GSTIN and the buyer GSTIN. A payment stores a typed reference. Checkout stays 403. No payment provider is wired."],
    ["Workshop a second person can run in two hours", "Should", "Must", "Must", "Implemented",
     "The pilot checklist returns a 120-minute script. The Workbench panel renders it. A second person has not yet been shown to run it."],
    ["Alert on a stored guidance change, silent when nothing changed", "Could", "Should", "Must", "Implemented",
     "A digest sends a line only when a stored guidance event is in the window. An empty window sends nothing and still advances the cadence."],
    ["Research search over stored filings, with a citation", "Could", "Should", "Should", "Implemented",
     "Filing Search and cite-only chat run on stored filings. An answer without a citation is refused."],
    ["Holdings-weighted published GCI for a file the fund provides", "Won’t", "Could", "Should", "Implemented",
     "Holdings weights published scores from a file the desk provides. Unscored names stay out of the figure. Registrar feeds are not connected. This shipped ahead of the plan grade."],
    ["Enterprise API quote", "Won’t", "Could", "Must", "Implemented",
     "POST /api/billing/quotes takes a plan, seats, a typed rupee amount, and company ids. An unlabeled or non-rankable name is refused. Enterprise and One-Stop also need citeable point-in-time history."],
    ["Point-in-time history deep enough for that buyer’s diligence", "Won’t", "Should", "Must", "Partial",
     "Enterprise and One-Stop quotes refuse a name without citeable_pit history at a rankable tier. Whether that history is deep enough for the buyer is still a diligence judgment."],
    ["Nifty names a paying desk named, labeled before they are sold", "Won’t", "Could", "Should", "Implemented",
     "A quote refuses a name that is not hand_labeled Established or Deep. Six Nifty names beyond the Sensex are in the hand-labeled set. The rest stay unlabeled and unsold."],
    ["One-Stop contract", "Won’t", "Won’t", "Could", "Implemented",
     "create_quote accepts plan onestop with the same diligence and redistribution gates. sign_msa signs only when the quote is signable. A signed contract is still a human step."],
    ["Renewal reason captured when a desk leaves", "Could", "Must", "Must", "Implemented",
     "end_subscription requires a reason from a fixed list. other needs a note."],
    ["Redistribution clause that forbids presenting GCI as advice", "Won’t", "Must", "Must", "Implemented",
     "The quote carries the clause. It is not signable until redistribution_accepted. The terms say a GCI figure is not advice, a rating, a target, or a Buy, Hold, or Sell."],
]
WONT = [
    ["Buy, Hold, Sell, or a target price", "Makes the product advice.", "H1 is answered and a registered process exists. Not this plan.", "Refused in the product"],
    ["Retail checkout", "Blocked until the sebi_retail memo.", "H3.", "Refused in the product. Registration returns 403."],
    ["A sentiment score or a price overlay sold as GCI", "Breaks the index.", "Never.", "Refused on public pages. Experimental analytics are a labeled seat flag."],
    ["Synthetic or demo history on a public page", "A published number is a record, not a sample.", "Never.", "Refused on public pages."],
    ["A score with no guidance citation or no actual citation", "The row is pending.", "Never.", "Refused. The row stays out of the score."],
    ["Live orders, quotes, or an OMS", "That is the terminal’s job.", "Never.", "Absent. Not offered."],
    ["A Bloomberg or AlphaSense clone", "Different budget, different product.", "Never.", "Absent. Not offered."],
    ["Books, GST filing, or payouts", "That is a different buyer. Not a CiteAlpha SKU.", "Never inside this plan.", "Not held. FinOps is a doorway to finops.citealpha.com and is not on Desk, Enterprise, or One-Stop."],
    ["Broker white-label badge in year 1", "Parked by the pricing sheet, and gated by H1 and H4.", "Year 2 and counsel.", "The badge endpoint exists and says it is not advice. A sale is still parked."],
    ["Quoting Enterprise on a thin cohort", "The highest ACV dies in diligence.", "F2 says the history is enough.", "Refused in the product. An Enterprise or One-Stop quote needs hand_labeled Established or Deep and citeable point-in-time history."],
    ["Calling 1,829 AIFs the market", "Most are not listed-equity desks.", "Never on a slide.", "Not a build. It is a rule for this note."],
]


def build_pdf():
    doc = BaseDocTemplate(
        PDF, pagesize=A4,
        title="CiteAlpha — Inception to profit",
        author="Ocotillo Innovation Private Limited",
        subject="Questions, MoSCoW, TAM, and gates for citealpha.com. 10 December 2026.",
    )
    cover = Frame(LEFT, 20 * mm, CONTENT_W, PAGE_H - 50 * mm, id="cover")
    body = Frame(LEFT, 15 * mm, CONTENT_W, PAGE_H - 29 * mm, id="body")
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover], onPage=cover_page),
        PageTemplate(id="body", frames=[body], onPage=header_footer),
    ])
    w = CONTENT_W
    story = []
    story.append(Spacer(1, 10 * mm))
    story.append(P("INCEPTION TO A PROFITABLE LIVE PRODUCT", "kicker"))
    story.append(P("CiteAlpha", "cover_title"))
    story.append(P(
        "The questions to close, the market as TAM, SAM, and SOM, the USP, the features on a MoSCoW scale, and the gates from a first conversation with a research desk to a product that covers its own team. The public host is citealpha.com.",
        "cover_sub",
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(HRule())
    meta = [
        [P("Product", "meta_l"), P("Guidance Credibility Index, on citealpha.com", "meta")],
        [P("Legal entity", "meta_l"), P("Ocotillo Innovation Private Limited", "meta")],
        [P("Buyer", "meta_l"), P("Indian equity research desks. Not retail. Not a books product.", "meta")],
        [P("Workbook", "meta_l"), P("Same folder, CiteAlpha_Inception_to_Profit_2026-12-10.xlsx", "meta")],
        [P("Date", "meta_l"), P("10 December 2026", "meta")],
    ]
    mt = Table(meta, colWidths=[32 * mm, w - 32 * mm])
    mt.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LINEBELOW", (0, 0), (-1, -2), 0.3, HAIR),
    ]))
    story.append(mt)
    story.append(Spacer(1, 4 * mm))
    story.append(P("HOW TO USE THIS NOTE", "kicker"))
    for line in [
        "1    TAM, SAM, SOM, and the USP are in section 2. The spreadsheet repeats them.",
        "2    Ask B1–B10 before adding a SKU or quoting Enterprise.",
        "3    Lock E1–E6. Section 5 says which of those locks are already in the product. A published number without a cite is not a pilot feature.",
        "4    A pilot is 8–12 desks, five seats, 30–60 days, with a price on the letter.",
        "5    Live means a stranger reaches a source, and finance can invoice.",
        "6    Profitable means contribution covers the dedicated team for three months. Edit the workbook; do not treat its defaults as a forecast.",
    ]:
        story.append(Paragraph(line, styles["meta"]))
    story.append(Spacer(1, 3 * mm))
    story.append(P(
        "Prices in the product’s pricing sheet are illustrative. SEBI counts are registers of legal entities, not a count of equity desks. Regulatory items are questions for counsel. This note is not a forecast and not a quote.",
        "small",
    ))
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())

    story.extend(section("company", "1.  What citealpha.com is"))
    story.append(callout(
        "<b>CiteAlpha is the Guidance Credibility Index for Indian listed companies.</b> A desk keeps its terminal for prices. CiteAlpha is where they see whether management delivered on a stated guidance number, with the guidance and the later actual each carrying a date, a metric, and a source. It is not a Buy, Hold, or Sell. It is not a sentiment score. It is not a cash, GST, or payments product."
    ))
    story.append(P(
        "The commercial shape already written down is one spine, not eight apps: filings to extract, match, cite, and review, then Score, Cite, Radar, Ledger, Data, and Holdings. Near-term money is a Desk seat. The highest ACV on the illustrative sheet is a data licence. One-Stop is a later contract for a buyer who wants one vendor. Retail is not offered. Operating finance is a different buyer. The intention is that it stays off this host. Section 5 records that the FinOps sister is still linked from the product list and from paid plans."
    ))
    story.append(P(
        "A number on the public screener or dossier is a published index level. It is shown with a confidence tier and a data date. It moves only by an appended ledger row and a same-day changelog entry. A row that lacks the guidance citation is not published. Those rules are the product. The questions in section E exist so a pilot does not quietly suspend them."
    ))

    story.extend(section("market", "2.  Market: TAM, SAM, SOM, and USP"))
    story.append(P(
        "There is no sourced market size, in rupees, for “Indian guidance-credibility software.” The business plan’s global alt-data range of about $5–19 billion and its India alt-data range of about $290 million rising to $2–4 billion are marked there as directional, and this note does not adopt them. The figures below are SEBI’s registers. They count legal entities. They do not count research seats, and they do not count willingness to pay."
    ))
    story.append(h2("TAM — the register, not the budget"))
    story.append(data_table(
        ["Register, 31 March 2026", "Count", "How to use it"],
        [
            ["Mutual funds", "54", "The equity research and portfolio teams inside these AMCs are in the TAM. The count of AMCs is not a count of desks."],
            ["Portfolio managers", "504", "PMS AUM Rs 41,41,718 crore and 2,15,712 clients. Many mandates are not active Indian equity research. The clients are not the buyers."],
            ["Alternative investment funds", "1,829", "Commitments about Rs 16.94 lakh crore. Category III was 434. Category I and II are mostly not listed-equity guidance desks."],
            ["Research analysts", "1,826", "Registered persons and firms. A large share are individuals. They are not 1,826 institutional seats."],
        ],
        [w * 0.28, w * 0.14, w * 0.58],
    ))
    story.append(P(
        "Table 1. Population registers from the SEBI Annual Report 2025-26. A later live register (9 December 2026) shows higher counts, including 2,085 AIFs, 547 portfolio managers, 63 mutual funds, and 2,475 research analysts. Use one date per slide. Do not add the rows into a single TAM.",
        "caption",
    ))
    story.append(h2("SAM — who can be sold this product"))
    story.append(P(
        "The serviceable market is an organisation whose job includes Indian listed equity and management guidance: the equity desk of an AMC, an equity PMS, a Category III fund that trades listed India, a sell-side research team, and an EM quant or data buyer who will licence a point-in-time history. Issuers and IR offices are a later Ledger sale, not the land. Retail research analysts who want a tip to resell are outside the SAM until H3 is opened. The rupee SAM is not calculated. It would be willing desks times a seat price times seats, and both the willingness and the seat count are B4, B10, and C3."
    ))
    story.append(h2("SOM — what the first year is allowed to mean"))
    story.append(data_table(
        ["Horizon", "SOM", "What it is not"],
        [
            ["First land phase", "The internal sequence: 8–12 pilot starts, then 3–6 paid Desk logos if the exit test is met.", "A forecast. It is a target in the sales sequence, not a result."],
            ["First year", "Those logos, plus referrals, plus an Enterprise quote only where the labeled history survives diligence.", "A percent of 1,829 AIFs, or of the research-analyst register."],
            ["Team-coverage illustration", "The workbook. At the placeholder seat price, seat revenue alone implies on the order of 45 Desk logos to cover an illustrative Rs 1.6 crore team.", "A quota."],
        ],
        [w * 0.24, w * 0.40, w * 0.36],
    ))
    story.append(P("Table 2. SOM. Obtainable means a named desk in a pilot, not a share of a register.", "caption"))
    story.append(KeepTogether([
        h2("USP"),
        callout(
            "<b>Keep the market terminal for prices. Use CiteAlpha for whether management delivered on stated guidance.</b> Every published point traces to a guidance statement and a later actual, each with its own date, metric, and source link. The desk draws its own conclusion."
        ),
    ]))
    story.append(P(
        "That is the claim that is still specific. Terminals own prices, news, and a filing pile. Sentiment products own tone. A filings browser owns search. None of those, as a category, is a longitudinal delivery record a second analyst can re-open and audit. The moat, if it is earned, is the labeled India history and the rule that a number cannot move in silence. It is not earned by a broader feature list."
    ))
    story.append(data_table(
        ["Usual pitch", "Why it is not the USP"],
        [
            ["“AI research analyst”", "The buyer’s fear is a wrong cite. A model that drafts is not the thing they pay for."],
            ["“Bloomberg for India”", "They already have a terminal. This product does not replace it."],
            ["“Alpha” or a backtest as the headline", "That is a performance claim. H7. The delivery sentence is the headline."],
            ["“All of Nifty, scored”", "Only the hand-labeled, dual-cited set is publishable. F1 is the sentence."],
            ["FinOps, cash, or GST", "Wrong buyer. Wrong host."],
        ],
        [w * 0.34, w * 0.66],
    ))
    story.append(P("Table 3. Claims that miss the USP.", "caption"))
    story.append(h2("Positioning"))
    story.append(data_table(
        ["Line", "Statement"],
        [
            ["Category", "A guidance-delivery index and evidence dossier for Indian equities."],
            ["For whom", "The analyst and the head of research at an Indian equity desk, and later a data buyer who wants the history."],
            ["Job", "Screen delivery, open the cite, and use it in a note or an investment-committee appendix."],
            ["Alternative", "The terminal, the broker model, the concall recording, and memory."],
            ["Difference", "A dual-cited delivery record with a tier, an as-of date, and a public changelog."],
            ["Proof still required", "Minutes from B12, a price from B10, and a note that actually cited a row. Until then the USP is a hypothesis."],
        ],
        [w * 0.22, w * 0.78],
    ))
    story.append(P("Table 4. Positioning. The last row is why this is not homepage copy yet.", "caption"))
    story.append(h2("SWOT"))
    story.append(data_table(
        ["", "For this product"],
        [
            ["Strengths", "The job is narrow and the index rules are already strict. Public pages and paid seats are required to show the same number. India filings and concalls are the corpus global guidance tools do not cover well."],
            ["Weaknesses", "Publishable coverage is the constraint, not the chrome. Prices are illustrative. Billing is not on a live gateway. Enterprise ACV is not sellable ahead of the cohort."],
            ["Opportunities", "A growing set of PMS, AMC, and research-analyst registrations. Desks that already pay for a terminal and still rebuild guidance by hand. A data licence once the history is long enough."],
            ["Threats", "The desk’s alternative is free in the sense that memory and the terminal are already paid for. A terminal vendor can add a field. A single bad cite ends trust. Selling advice, or a thin index at an Enterprise price, ends the company faster."],
        ],
        [w * 0.20, w * 0.80],
    ))
    story.append(P("Table 5. SWOT. Strengths hold only while E1 and E5 hold.", "caption"))

    story.extend(section("order", "3.  Order of work"))
    story.append(data_table(
        ["Order", "Close these", "Allowed to start", "Not allowed yet"],
        [
            ["1", "B1–B13", "Fifteen desk conversations", "A new SKU, an Enterprise quote"],
            ["2", "C, D, E", "Beachhead and the scope locks", "Nifty as a promise, retail"],
            ["3", "F1, F2, I, J", "8–12 pilots on publishable names, price on the letter", "One-Stop, broker badge"],
            ["4", "H for the contract being signed, M", "A stranger’s workshop, a real invoice", "Calling billing live before M3"],
            ["5", "K on timesheets", "Renewals, and Enterprise only if F2 passes", "Ads, a second product, a labeling surge without a buyer"],
        ],
        [w * 0.12, w * 0.28, w * 0.32, w * 0.28],
    ))
    story.append(P("Table 6. Sequence. The last column waits.", "caption"))

    story.extend(section("questions", "4.  The questions"))
    story.append(P("Each question names the evidence that closes it. A status report that copies the question without that evidence is still open."))
    n = 0
    for key, title, intro, items in SECTIONS:
        story.extend(section(key, title))
        story.append(P(intro))
        for item in items:
            story.append(question(*item))
            n += 1
    story.append(P(f"{n} questions.", "caption"))

    story.extend(section("moscow", "5.  Features on a MoSCoW scale"))
    n_imp = sum(1 for row in FEATURES if row[4] == "Implemented")
    n_part = sum(1 for row in FEATURES if row[4] == "Partial")
    n_miss = sum(1 for row in FEATURES if row[4] == "Not implemented")
    miss_phrase = (
        f"{n_miss} is not implemented"
        if n_miss == 1
        else f"{n_miss} are not implemented"
    )
    story.append(P(
        "<b>Must</b> means that horizon does not start without it. <b>Should</b> is the next work after the Must line. <b>Could</b> waits for a design partner to ask. <b>Won’t</b> is outside this plan until the question named in the next table is reopened. The last column is a reading of the product on 10 December 2026 after the inception-gap build (PLAN_INCEPTION_GAPS.md). <b>Implemented</b> means the behaviour is in the product. <b>Partial</b> means a named piece is in and a named piece is not. <b>Not implemented</b> means it is absent. A plan grade of Won’t can still be in the product. Holdings is that case. A feature being built does not close the desk, counsel, or price questions. A stranger has not been timed on the dossier."
    ))
    story.append(P(
        f"Of the {len(FEATURES)} features, {n_imp} are implemented, {n_part} are partial, and {miss_phrase}."
    ))
    feat_head = [Paragraph(h, styles["th"]) for h in ["Feature", "Pilot", "Live Desk", "Profit", "In the product"]]
    feat_body = []
    for name, pilot, live, profit, status, where in FEATURES:
        feat_body.append([
            Paragraph(name, styles["td_b"]),
            Paragraph(pilot, styles["td"]),
            Paragraph(live, styles["td"]),
            Paragraph(profit, styles["td"]),
            Paragraph(f"<b>{status}.</b> {where}", styles["td"]),
        ])
    feat = Table([feat_head] + feat_body, colWidths=[w * 0.28, w * 0.10, w * 0.12, w * 0.10, w * 0.40], repeatRows=1)
    feat.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("GRID", (0, 0), (-1, -1), 0.25, RULE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, ROW]),
    ]))
    story.append(feat)
    story.append(P("Table 7. MoSCoW, with what the product does today. Pilot is an evaluation desk. Live Desk is a firm the founder has not trained by hand. Profit is the set that makes renewal and a data contract possible.", "caption"))
    story.append(h2("Won’t, until a named question is reopened"))
    story.append(data_table(
        ["Feature", "Why it is out", "Reopen only if", "In the product"],
        WONT,
        [w * 0.24, w * 0.26, w * 0.24, w * 0.26],
    ))
    story.append(P("Table 8. Out of plan, and whether the product already refuses it.", "caption"))

    story.extend(section("rules", "6.  Regulatory gates, in operating language"))
    story.append(data_table(
        ["Gate", "Bites when", "Posture until counsel says otherwise"],
        [
            ["SEBI research analyst", "We are held to be giving research or advice, or advertising performance.", "Publish facts, tier, date, and sources. No recommendation. H1 is still open."],
            ["Retail", "A consumer can pay for a tip or a score.", "Do not offer it."],
            ["Index integrity", "A published number is convenient to edit.", "Ledger plus changelog, or the number does not change. This one is not waiting on counsel."],
            ["DPDP", "We hold seat-holder personal data. Main duties from May 2027.", "A privacy notice now. This product does not hold bank statements."],
            ["Redistribution", "A data buyer shows GCI as a rating or a call.", "The contract forbids that presentation."],
        ],
        [w * 0.24, w * 0.38, w * 0.38],
    ))
    story.append(P("Table 9. Operating posture. Not a legal opinion.", "caption"))

    story.extend(section("profit", "7.  The shape of covering a team"))
    story.append(callout(
        "<b>These are not forecasts and not prices.</b> The defaults match the illustrative pricing sheet and a four-person team at Rs 40 lakh a year fully loaded, Rs 1.6 crore. Change every input in the workbook. If B10 comes back far from Rs 45,000, this table is void.",
        bg=AMBER_BG, bar=HexColor("#92400e"),
    ))
    story.append(P(
        "Placeholder seat price Rs 45,000 a year. Eight seats on a logo is Rs 3.6 lakh a year of seat revenue. Onboarding six hours and one support hour a month, at a placeholder Rs 800 an hour, costs Rs 14,400 in year one. Contribution is Rs 3,45,600. Covering Rs 1.6 crore takes about 46 such logos if no data contract exists. One Enterprise contract at Rs 25 lakh, the bottom of the illustrative band, is about seven of those logos. One at Rs 40 lakh is about twelve. Two data contracts at Rs 40 lakh do not, by themselves, cover that team unless the price is toward the top of the band or the team is smaller. The business plan’s year-1 sketch — convert 30–40 percent of pilots and sign one or two APIs — is an illustration of a land motion. It is not company-level profit at this team cost, and it is not a result."
    ))
    story.append(P(
        "The cost that actually decides the year is labeling time, which K2 has to measure. Seat gross margin looks high because the software incremental cost is small. The team is fixed. A thin cohort makes the fixed team unrecoverable, because Enterprise, the only large cheque on the sheet, cannot be quoted."
    ))
    story.append(data_table(
        ["Gate", "You may say", "You may not say"],
        [
            ["Interviews open", "We are listening to research desks.", "We are in market."],
            ["E locked, F1 said out loud, price on a letter", "We are in a pilot on publishable names.", "The Sensex is scored."],
            ["M1–M5 done", "A Desk can buy and reach a source.", "We are a data platform."],
            ["F2 passed and a contract is signed", "We have a data licence.", "We cover Nifty."],
            ["K1 layer 3 for three months", "This team is covered by contribution.", "We have won Indian research."],
        ],
        [w * 0.32, w * 0.34, w * 0.34],
    ))
    story.append(P("Table 10. Vocabulary.", "caption"))

    story.extend(section("sources", "8.  Sources"))
    for i, text in enumerate([
        "SEBI Annual Report 2025-26: 54 mutual funds, 504 portfolio managers, PMS AUM Rs 41,41,718 crore and 2,15,712 clients, 1,829 AIFs of which Category III 434, AIF commitments Rs 16,94,262 crore, 1,826 research analysts. Figures as on 31 March 2026.",
        "SEBI recognised-intermediary register as displayed 9 December 2026: 2,085 AIFs, 547 portfolio managers, 63 mutual funds, 2,475 research analysts. A later date, not a second TAM.",
        "docs/customer/PRICING.md: illustrative Desk Rs 45,000 per seat per year; Enterprise API Rs 25–80 lakh; One-Stop Rs 40 lakh–1.2 crore. GST extra. Pilot exit criteria included.",
        "docs/SKU_SALES_SEQUENCE.md: land 8–12 pilots, 3–6 paid Desk logos; Data ranked highest ACV; do not lead with Radar or One-Stop.",
        "docs/BUSINESS_PLAN.md: alt-data ranges marked directional and not adopted here. Year-1 conversion of 30–40% of pilots and 1–2 APIs is that document’s illustration.",
        "docs/kb/13-commercial.md: retail not offered until sebi_retail. Published GCI stays open; seat tools are gated. Razorpay/Stripe not wired.",
        "Index rules: hand-labeled, dual-cited rows only; tier beside the number; ledger and same-day changelog. docs/kb and the index-integrity rule. Section 5 is a reading of the code on this date: a public number may also be extracted_verified, and those names stay provisional and unranked.",
        "Product reading, 10 December 2026, from portfolio.py, orgs.py, billing.py, score_policy.py, score_ledger.py, holdings.py, labeling.py, legal.py, notifications.py, pilot_checklist.py, badge.py, and the hand-labeled Sensex, Nifty, and P1 files. Not a production crawl and not a count of publishable scores.",
        "DPDP Rules notified 13 November 2025; substantive duties from May 2027. Chambers Fintech 2026, India.",
        "Companion operating-finance note, GreenAccount inception to profit, same date. That buyer is not this one.",
    ], 1):
        story.append(Paragraph(f"<b>{i}.</b>  {text}", styles["small"]))
    story.append(Spacer(1, 6))
    story.append(P(
        "Prepared for Ocotillo Innovation Private Limited. Not legal advice. Not a forecast. Not a customer quote. Edit the workbook rather than this page when an input changes.",
        "small",
    ))
    doc.build(story)
    return n


NAVY_HEX = "1E3A5F"
FILL_NAVY = PatternFill("solid", fgColor=NAVY_HEX)
FILL_ROW = PatternFill("solid", fgColor="F5F5F4")
FILL_AMBER = PatternFill("solid", fgColor="FEF3C7")
FILL_IN = PatternFill("solid", fgColor="E8EEF5")
FONT_W = Font(name="Calibri", size=11, color="FFFFFF", bold=True)
FONT_B = Font(name="Calibri", size=11, bold=True)
FONT_N = Font(name="Calibri", size=11)
FONT_S = Font(name="Calibri", size=10, color="57534E")
THIN = Border(
    left=Side(style="thin", color="D6D3D1"),
    right=Side(style="thin", color="D6D3D1"),
    top=Side(style="thin", color="D6D3D1"),
    bottom=Side(style="thin", color="D6D3D1"),
)
WRAP = Alignment(wrap_text=True, vertical="top")


def write_header(ws, headers, widths):
    for col, (h, width) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(1, col, h)
        cell.fill = FILL_NAVY
        cell.font = FONT_W
        cell.alignment = WRAP
        ws.column_dimensions[get_column_letter(col)].width = width
    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}1"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.oddHeader.left.text = "CiteAlpha inception to profit"
    ws.oddFooter.left.text = "Ocotillo Innovation Private Limited · Internal · Not a forecast"
    ws.oddFooter.right.text = "Page &P of &N"


def paint_body(ws, start, end, cols):
    for r in range(start, end + 1):
        for c in range(1, cols + 1):
            cell = ws.cell(r, c)
            cell.font = FONT_N
            cell.alignment = WRAP
            cell.border = THIN
            if r % 2 == 0:
                cell.fill = FILL_ROW
        ws.row_dimensions[r].height = 48


def build_xlsx(n_questions):
    wb = Workbook()

    cover = wb.active
    cover.title = "Read me"
    cover.sheet_properties.pageSetUpPr.fitToPage = True
    cover.page_setup.fitToWidth = 1
    cover.page_setup.fitToHeight = 1
    cover.page_setup.paperSize = cover.PAPERSIZE_A4
    cover.column_dimensions["A"].width = 28
    cover.column_dimensions["B"].width = 110
    rows = [
        ("CiteAlpha inception to profit", "10 December 2026"),
        ("Product", "Guidance Credibility Index on citealpha.com"),
        ("Legal entity", "Ocotillo Innovation Private Limited"),
        ("What this file is", "The working book behind the PDF of the same name. Yellow cells are inputs. Everything else on Profit sketch is a formula."),
        ("What this file is not", "Not a forecast, not a customer quote, not legal advice. Illustrative prices come from docs/customer/PRICING.md."),
        ("TAM", "SEBI registers of mutual funds, portfolio managers, AIFs, and research analysts. Do not add them into one number. Do not use the business plan’s unsourced alt-data ranges."),
        ("SAM", "Equity research desks that will pay for a dual-cited delivery record. Not all AIFs. Not retail."),
        ("SOM", "8–12 pilots and 3–6 paid Desk logos is an internal target, not a result. Team-coverage maths live on Profit sketch."),
        ("USP", "Keep the terminal for prices. CiteAlpha is whether management delivered, with both cites."),
        ("How to use Questions", "In the product is a reading of the code and pages on 10 December 2026. Not a build means a desk, counsel, or commercial answer. Fill Status and Answer. A row is closed only when the evidence in Closed when exists. A built feature does not close the row."),
        ("How to use MoSCoW", "In the product is Implemented, Partial, or Not implemented. Do not treat a plan grade as a build status. Holdings is implemented and still graded Won't for the pilot."),
        ("How to use Profit sketch", "Edit the yellow inputs only. Logos to cover the team and the Enterprise comparison recalculate."),
        ("Companion PDF", "CiteAlpha_Inception_to_Profit_2026-12-10.pdf"),
    ]
    for i, (a, b) in enumerate(rows, 1):
        cover.cell(i, 1, a).font = FONT_B
        cover.cell(i, 2, b).font = FONT_N
        cover.cell(i, 1).alignment = WRAP
        cover.cell(i, 2).alignment = WRAP
        cover.row_dimensions[i].height = 32
    cover.row_dimensions[1].height = 24
    cover.cell(1, 1).font = Font(name="Calibri", size=16, bold=True, color=NAVY_HEX)
    cover.oddFooter.right.text = "Page &P of &N"
    cover.page_setup.orientation = "landscape"
    cover.print_title_rows = "1:1"
    cover.page_setup.horizontalCentered = True
    cover.sheet_view.showGridLines = False

    tam = wb.create_sheet("TAM SAM SOM USP")
    write_header(tam, ["Item", "Figure or statement", "Use", "Do not use", "Source"], [28, 55, 40, 40, 45])
    tam_rows = [
        ("Population — mutual funds", "54", "Equity teams inside AMCs are in the TAM", "A count of desks or budgets", "SEBI Annual Report 2025-26, 31 March 2026"),
        ("Population — portfolio managers", "504; AUM Rs 41,41,718 crore; 2,15,712 clients", "Equity PMS may be buyers", "Treating every client as a buyer", "SEBI Annual Report 2025-26"),
        ("Population — AIFs", "1,829 total; Category III 434; commitments Rs 16,94,262 crore", "Category III listed-equity funds may be in the SAM", "Adding all AIFs into one TAM", "SEBI Annual Report 2025-26"),
        ("Population — research analysts", "1,826", "Context for the profession", "1,826 institutional seats", "SEBI Annual Report 2025-26, Table 4.37"),
        ("Later register, 9 Dec 2026", "AIF 2,085; PMS 547; MF 63; RA 2,475", "A second date if a slide needs ‘today’", "Mixing this date with 31 March figures in one total", "SEBI recognised-intermediary list"),
        ("Spend TAM", "Not adopted", "Say there is no sourced guidance-software TAM", "Business plan alt-data ranges ($5–19bn; India $290m to $2–4bn), which that plan marks as directional only", "docs/BUSINESS_PLAN.md"),
        ("SAM", "Indian listed-equity research desks that will pay for a dual-cited delivery record", "PMS equity, AMC equity, sell-side, later EM data buyers", "Retail RAs, Category I and II AIFs, IR as the land motion", "This note, section 2"),
        ("SOM — land target", "8–12 pilots, then 3–6 paid Desk logos", "A planning target", "A forecast or a result", "docs/SKU_SALES_SEQUENCE.md"),
        ("SOM — team illustration", "See Profit sketch", "Editable", "A quota", "Workbook"),
        ("USP", "Keep the terminal for prices. CiteAlpha shows whether management delivered, both sides cited.", "Internal pitch and, after B10, the site", "AI analyst, Bloomberg replacement, alpha, all of Nifty", "Product definition"),
        ("Category", "Guidance-delivery index and evidence dossier", "Positioning", "Sentiment, recommendations, cash/GST", "This note"),
        ("Proof still required", "Minutes to reconstruct one name, a price the signer will pay, one note that cited a row", "Close B8, B10, B12", "Printing the USP as a measured fact", "Questions B"),
    ]
    for i, row in enumerate(tam_rows, 2):
        for c, val in enumerate(row, 1):
            tam.cell(i, c, val)
    paint_body(tam, 2, 1 + len(tam_rows), 5)
    tam.auto_filter.ref = f"A1:E{1+len(tam_rows)}"
    tam.oddHeader.left.text = "TAM, SAM, SOM, USP"
    tam.print_title_rows = "1:1"
    tam.page_setup.orientation = "landscape"
    tam.page_margins.left = 0.5
    tam.page_margins.right = 0.5

    qs = wb.create_sheet("Questions")
    write_header(
        qs,
        ["ID", "Section", "Question", "Closed when", "Blocks", "Already in hand", "In the product", "Product evidence", "Status", "Answer / evidence"],
        [8, 22, 48, 40, 24, 36, 18, 42, 14, 36],
    )
    status = DataValidation(type="list", formula1='"Open,Closed,Not applicable"', allow_blank=True)
    built = DataValidation(type="list", formula1='"Implemented,Partial,Not implemented,Not a build"', allow_blank=False)
    qs.add_data_validation(status)
    qs.add_data_validation(built)
    r = 2
    for key, title, intro, items in SECTIONS:
        for qid, text, closed, blocks, known in items:
            found = BUILD.get(qid)
            prod, evidence = found if found else ("Not a build", "A desk answer, counsel, or a commercial decision. Not an engineering item.")
            vals = [qid, title.split("  ", 1)[-1] if "  " in title else title, text, closed, blocks, known or "", prod, evidence, "Open", ""]
            for c, val in enumerate(vals, 1):
                qs.cell(r, c, val)
            r += 1
    last_q = r - 1
    paint_body(qs, 2, last_q, 10)
    built.add(f"G2:G{last_q}")
    status.add(f"I2:I{last_q}")
    for row in qs.iter_rows(min_row=2, max_row=last_q, min_col=9, max_col=10):
        for cell in row:
            cell.fill = FILL_IN
    for row in range(2, last_q + 1):
        cell = qs.cell(row, 7)
        cell.fill = {
            "Implemented": PatternFill("solid", fgColor="DCEBDD"),
            "Partial": FILL_AMBER,
            "Not implemented": PatternFill("solid", fgColor="F3D6D6"),
        }.get(cell.value, FILL_ROW if row % 2 == 0 else PatternFill("solid", fgColor="FFFFFF"))
    qs.auto_filter.ref = f"A1:J{last_q}"
    qs.auto_filter.add_sort_condition("A2:A{0}".format(last_q))
    qs.print_title_rows = "1:1"
    qs.page_setup.orientation = "landscape"
    qs.oddHeader.left.text = "Questions — fill Status and Answer"
    assert last_q - 1 == n_questions

    mos = wb.create_sheet("MoSCoW")
    write_header(mos, ["Feature", "Pilot", "Live Desk", "Profit", "In the product", "Where this was read"], [42, 12, 14, 12, 18, 62])
    for i, row in enumerate(FEATURES, 2):
        for c, val in enumerate(row, 1):
            mos.cell(i, c, val)
    paint_body(mos, 2, 1 + len(FEATURES), 6)
    grade = DataValidation(type="list", formula1='"Must,Should,Could,Wont"', allow_blank=False)
    prod_grade = DataValidation(type="list", formula1='"Implemented,Partial,Not implemented"', allow_blank=False)
    mos.add_data_validation(grade)
    mos.add_data_validation(prod_grade)
    grade.add(f"B2:D{1+len(FEATURES)}")
    prod_grade.add(f"E2:E{1+len(FEATURES)}")
    for i, row in enumerate(FEATURES, 2):
        cell = mos.cell(i, 5)
        cell.fill = {
            "Implemented": PatternFill("solid", fgColor="DCEBDD"),
            "Partial": FILL_AMBER,
            "Not implemented": PatternFill("solid", fgColor="F3D6D6"),
        }.get(row[4], FILL_ROW)
    mos.auto_filter.ref = f"A1:F{1+len(FEATURES)}"
    mos.print_title_rows = "1:1"
    mos.page_setup.orientation = "landscape"
    for col in ("B", "C", "D"):
        mos.column_dimensions[col].width = 14

    wont = wb.create_sheet("Wont")
    write_header(wont, ["Feature", "Why it is out", "Reopen only if", "In the product"], [36, 42, 42, 48])
    for i, row in enumerate(WONT, 2):
        for c, val in enumerate(row, 1):
            wont.cell(i, c, val)
    paint_body(wont, 2, 1 + len(WONT), 4)
    wont.auto_filter.ref = f"A1:D{1+len(WONT)}"
    wont.print_title_rows = "1:1"
    wont.page_setup.orientation = "landscape"

    reg = wb.create_sheet("Regulatory")
    write_header(reg, ["Gate", "Bites when", "Posture until counsel says otherwise", "Question"], [28, 45, 55, 14])
    reg_rows = [
        ("SEBI research analyst", "Product is held to be research or advice, or ads claim performance", "Facts, tier, date, sources. No recommendation.", "H1"),
        ("Retail", "A consumer can pay", "Not offered until sebi_retail", "H3"),
        ("Index integrity", "A published number would be edited in place", "Ledger row and same-day changelog, or no change", "E5"),
        ("DPDP", "Seat-holder personal data. Main duties from May 2027", "Privacy notice now. No bank statements.", "H5"),
        ("Redistribution", "A data buyer presents GCI as a rating or a call", "Contract forbids that presentation", "H6"),
        ("Billing", "We collect rupees", "GST invoice. Gateway is not wired; do not claim live checkout.", "H8"),
    ]
    for i, row in enumerate(reg_rows, 2):
        for c, val in enumerate(row, 1):
            reg.cell(i, c, val)
    paint_body(reg, 2, 1 + len(reg_rows), 4)
    reg.print_title_rows = "1:1"
    reg.page_setup.orientation = "landscape"
    reg.oddHeader.left.text = "Regulatory gates — not a legal opinion"

    inp = wb.create_sheet("Inputs")
    inp.sheet_properties.pageSetUpPr.fitToPage = True
    inp.page_setup.fitToWidth = 1
    inp.page_setup.fitToHeight = 1
    inp.page_setup.orientation = "landscape"
    inp.page_setup.paperSize = inp.PAPERSIZE_A4
    inp.column_dimensions["A"].width = 42
    inp.column_dimensions["B"].width = 22
    inp.column_dimensions["C"].width = 78
    headers = ["Input", "Value", "What it is"]
    for c, h in enumerate(headers, 1):
        cell = inp.cell(1, c, h)
        cell.fill = FILL_NAVY
        cell.font = FONT_W
    inputs = [
        ("Seat price, Rs per year", 45000, "Illustrative Desk price from PRICING.md. Replace with B10."),
        ("Seats per paying logo", 8, "Placeholder. Desk band in the sheet is 5–25 seats."),
        ("Loaded hour, Rs", 800, "Placeholder. Replace with payroll."),
        ("Onboarding hours, once per logo", 6, "Pricing sheet mentions a 2-hour workshop. Extra hours are for the rest of kickoff."),
        ("Support hours per logo per month", 1, "Placeholder after onboarding."),
        ("Dedicated team cost, Rs per year", 16000000, "Illustration only: 4 people × Rs 40 lakh fully loaded. Not a budget."),
        ("Enterprise price used, Rs per year", 4000000, "Inside the illustrative Rs 25–80 lakh band. Not a quote."),
        ("Enterprise floor, Rs per year", 2500000, "Bottom of the illustrative band."),
        ("One-Stop floor, Rs per year", 4000000, "Bottom of the illustrative Rs 40 lakh–1.2 crore band."),
        ("Pilot starts, land target", 12, "Upper end of the 8–12 target in the sales sequence. Not a result."),
        ("Paid logos, land target", 6, "Upper end of the 3–6 target. Not a result."),
        ("Pilot conversion used for a check", 0.35, "Business plan’s illustrative 30–40% band, midpoint. Not a measured rate."),
    ]
    for i, (label, val, note) in enumerate(inputs, 2):
        inp.cell(i, 1, label).font = FONT_B
        inp.cell(i, 1).alignment = WRAP
        cell = inp.cell(i, 2, val)
        cell.font = FONT_B
        cell.fill = FILL_AMBER
        cell.number_format = "0.00" if isinstance(val, float) else "#,##0"
        inp.cell(i, 3, note).font = FONT_S
        inp.cell(i, 3).alignment = WRAP
        inp.row_dimensions[i].height = 32
        for c in range(1, 4):
            inp.cell(i, c).border = THIN
    inp.freeze_panes = "A2"
    inp.oddHeader.left.text = "Yellow cells are the only inputs"
    inp.oddFooter.right.text = "Page &P of &N"
    inp.print_title_rows = "1:1"
    inp.auto_filter.ref = "A1:C13"

    # Named ranges via cell refs used by Profit sketch: Inputs!B2 etc.
    prof = wb.create_sheet("Profit sketch")
    write_header(prof, ["Line", "Formula result", "How it is calculated", "Reading"], [42, 22, 55, 45])
    # Row map of Inputs: B2 seat ... B13 conversion
    lines = [
        ("Logo ARR, Rs per year", "=Inputs!B2*Inputs!B3", "Seat price × seats per logo", "Placeholder revenue for one paying desk."),
        ("Year-1 cost to serve, Rs", "=Inputs!B5*Inputs!B4+Inputs!B6*12*Inputs!B4", "Onboarding hours × hour cost, plus monthly support × 12 × hour cost", "Does not include labeling time. That is K2."),
        ("Year-1 contribution per logo, Rs", "=B2-B3", "Logo ARR minus year-1 cost to serve", "Positive contribution is not a profitable company."),
        ("Logos to cover the team, seats only", '=IF(B4<=0,"Set a positive contribution",Inputs!B7/B4)', "Team cost ÷ contribution per logo", "If this is large, seat ARR alone does not carry the team."),
        ("One Enterprise contract, logo-equivalents", '=IF(B4<=0,"—",Inputs!B8/B4)', "Enterprise price used ÷ contribution per logo", "How many Desk logos one mid-band contract replaces."),
        ("Enterprise floor, logo-equivalents", '=IF(B4<=0,"—",Inputs!B9/B4)', "Floor ÷ contribution", "The bottom of the band covers fewer logos."),
        ("One-Stop floor, logo-equivalents", '=IF(B4<=0,"—",Inputs!B10/B4)', "One-Stop floor ÷ contribution", "Same arithmetic, different contract."),
        ("Land-target seat ARR, Rs", "=Inputs!B12*B2", "Paid-logo target × logo ARR", "Only if the land target is met. It is a target."),
        ("Land-target ARR ÷ team", '=IF(Inputs!B7=0,"—",B9/Inputs!B7)', "Land-target seat ARR ÷ team cost", "Well below 1 means the land target does not cover this team."),
        ("Illustrative pilots that convert", "=Inputs!B11*Inputs!B13", "Pilot target × illustrative conversion", "The business plan’s 30–40% is not a measured rate."),
        ("Team covered by one Enterprise at the price used", '=IF(Inputs!B7=0,"—",Inputs!B8/Inputs!B7)', "Enterprise price ÷ team cost", "Below 1 means one contract does not cover the team."),
        ("Team covered by one contract at the floor", '=IF(Inputs!B7=0,"—",Inputs!B9/Inputs!B7)', "Floor ÷ team cost", "Read with the row above."),
    ]
    for i, (label, formula, how, reading) in enumerate(lines, 2):
        prof.cell(i, 1, label).font = FONT_B
        prof.cell(i, 2, formula).font = FONT_N
        prof.cell(i, 2).number_format = '#,##0.00'
        prof.cell(i, 3, how).font = FONT_S
        prof.cell(i, 4, reading).font = FONT_S
    paint_body(prof, 2, 1 + len(lines), 4)
    for row in prof.iter_rows(min_row=2, max_row=1 + len(lines), min_col=2, max_col=2):
        for cell in row:
            cell.fill = FILL_IN
    prof.row_dimensions[1].height = 22
    note_row = 2 + len(lines) + 1
    prof.cell(note_row, 1, "Labeling is not in the cost-to-serve row. Put measured hours in Inputs only after K2. Do not type over column B.").font = FONT_S
    prof.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=4)
    prof.print_title_rows = "1:1"
    prof.page_setup.orientation = "landscape"
    prof.oddHeader.left.text = "Profit sketch — formulas, not a forecast"
    prof.page_setup.fitToWidth = 1
    prof.page_setup.fitToHeight = 1

    gates = wb.create_sheet("Gates")
    write_header(gates, ["Gate", "You may say", "You may not say"], [40, 45, 40])
    gate_rows = [
        ("Interviews open", "We are listening to research desks.", "We are in market."),
        ("Scope locked, coverage said out loud, price on the letter", "We are in a pilot on publishable names.", "The Sensex is scored."),
        ("Stranger can reach a source, and an invoice exists", "A Desk can buy.", "We are a data platform."),
        ("History passes that buyer’s diligence", "We have a data licence.", "We cover Nifty."),
        ("Contribution covers the team for three months", "This team is covered.", "We have won Indian research."),
    ]
    for i, row in enumerate(gate_rows, 2):
        for c, val in enumerate(row, 1):
            gates.cell(i, c, val)
    paint_body(gates, 2, 1 + len(gate_rows), 3)
    gates.print_title_rows = "1:1"
    gates.page_setup.orientation = "landscape"
    gates.page_setup.fitToHeight = 1

    src = wb.create_sheet("Sources")
    write_header(src, ["#", "Source", "Use in this file"], [6, 80, 40])
    sources = [
        "SEBI Annual Report 2025-26, figures as on 31 March 2026.",
        "SEBI recognised-intermediary counts displayed 9 December 2026, as a later date only.",
        "docs/customer/PRICING.md — illustrative prices and pilot exit criteria.",
        "docs/SKU_SALES_SEQUENCE.md — land targets and ACV rank.",
        "docs/BUSINESS_PLAN.md — directional alt-data ranges, not adopted; year-1 conversion illustration.",
        "docs/kb/13-commercial.md — retail gate, market scope, billing not wired.",
        "Index-integrity rules — dual cite, tier, ledger, changelog.",
        "Product reading, 10 December 2026: portfolio.py catalog; orgs.py plans; billing.py; score_policy.py; score_ledger.py; holdings.py; labeling.py; legal.py; notifications.py; pilot_checklist.py; badge.py; hand_labeled.py and the Sensex, Nifty, and P1 sets. Not a production crawl.",
        "DPDP Rules notified 13 November 2025; substantive duties from May 2027.",
    ]
    for i, text in enumerate(sources, 2):
        src.cell(i, 1, i - 1)
        src.cell(i, 2, text)
        src.cell(i, 3, "Cited")
    paint_body(src, 2, 1 + len(sources), 3)
    src.print_title_rows = "1:1"
    src.page_setup.orientation = "landscape"
    src.page_setup.fitToWidth = 1
    src.page_setup.fitToHeight = 1

    for ws in wb.worksheets:
        ws.page_margins.left = 0.5
        ws.page_margins.right = 0.5
        ws.page_margins.top = 0.7
        ws.page_margins.bottom = 0.6
        ws.page_margins.header = 0.3
        ws.page_margins.footer = 0.3
        ws.sheet_view.zoomScale = 110
        ws.oddFooter.left.text = "Ocotillo Innovation Private Limited · Internal · 10 December 2026"
        ws.oddFooter.right.text = "Page &P of &N"
        ws.print_options.horizontalCentered = True

    wb.properties.title = "CiteAlpha inception to profit"
    wb.properties.creator = "Ocotillo Innovation Private Limited"
    wb.properties.subject = "Questions, TAM, MoSCoW, and an editable profit sketch. Not a forecast."
    wb.save(XLSX)


if __name__ == "__main__":
    n = build_pdf()
    build_xlsx(n)
    print(PDF)
    print(XLSX, "questions", n)
