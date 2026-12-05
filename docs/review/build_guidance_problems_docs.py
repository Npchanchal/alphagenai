#!/usr/bin/env python3
"""Build PDF + Word + figures for Guidance_Problems_GCI_Algorithms_Taxonomy_05_Dec_2026."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets" / "guidance_problems"
PDF_OUT = ROOT / "Guidance_Problems_GCI_Algorithms_Taxonomy_05_Dec_2026.pdf"
DOCX_OUT = ROOT / "Guidance_Problems_GCI_Algorithms_Taxonomy_05_Dec_2026.docx"

_ASCII = str.maketrans(
    {
        "\u2014": "-",
        "\u2013": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
        "\u00d7": "x",
        "\u2248": "~",
        "\u2265": ">=",
        "\u2264": "<=",
        "\u2192": "->",
        "\u00b7": "-",
        "\u2260": "!=",
        "\u00bb": ">>",
        "\u00ab": "<<",
    }
)


def _t(text: str) -> str:
    return text.translate(_ASCII)


# --- Taxonomy rows (problem, signal, surface, example) ---
TAXONOMY = [
    ["A1", "Sandbagging / low-balling", "Persistent beats; Bias >> 50; wide clearance", "Bias, Setting; v4 beat floor", "Chronic large beats sold as credibility"],
    ["A2", "Over-promising", "Persistent misses; Bias << 50", "Bias, Profile usually_below", "Double-digit guide, mid-single actual"],
    ["A3", "Wide / empty ranges", "Width >> peer median; still met", "Setting; Range-P / Core width loss", "0-15% growth that always hits"],
    ["A4", "False precision", "Tight point under poor visibility", "v4.2 width floor; Setting clearance", "Point NIM cleared every year"],
    ["A5", "Metric cherry-picking", "Easy metrics only dual-cited", "Composite breadth / tier; Growth Acc.", "Revenue guided; margins never"],
    ["A6", "Qualitative fog", "No number+unit+period", "Excluded; Qual / Commitments", "Robust demand, nothing verifiable"],
    ["A7", "Hidden assumptions", "FX/tax/shares omitted beside number", "Basis fields; labeling note", "CC guide without FX path"],
    ["A8", "One-sided bounds", "Floor/ceiling always looks met", "Setting clearance; Core one-sided", "At least 20% when runs 28-30%"],
    ["A9", "Bundled framing", "Guide buried in results PDF", "Filing walk + dual cite", "Bad outlook mid results release"],
    ["B1", "Walk-downs", "In-year cuts before results", "RevDisc; Profile walk_down; Core", "Jan band ~ actual; April missed"],
    ["B2", "Walk-ups", "Late raises reset the bar", "RevDisc; Profile walk_up", "Raise into beat narrative"],
    ["B3", "Silent withdrawal", "Metric dropped / not reiterated", "Flag-W (-15); row excluded", "Stops FCF guide after miss year"],
    ["B4", "Delayed update", "Material gap; late soft update", "RevDisc; Visibility companion", "Guide intact until days before print"],
    ["B5", "Emphasis games", "Cut soft; raise shouted", "Out (tone); numbers still scored", "Cut buried; raise in headline"],
    ["B6", "Unbundling updates", "Form change when news is bad", "Flag-W; Cov if no replacement", "Do not rely on prior guide"],
    ["C1", "Definition shifts", "Same label, new meaning", "Flag-D (-10)", "Organic excludes new category"],
    ["C2", "Basis switches", "CC/non-GAAP vs reported mismatch", "Basis gate (unscored)", "Guided CC; actual INR growth"],
    ["C3", "Non-GAAP discretion", "Recurring one-offs excluded", "Catalog + Flag-D if redefined", "Adj. EBITDA ex transformation"],
    ["C4", "Restatements / re-bases", "Prior promise incomparable", "Flag-R (-15)", "Restated perimeter mid-cycle"],
    ["C5", "Unit / perimeter tricks", "Segment/consol; India/global", "Scope + Basis / Flag-D", "India volume vs global actual"],
    ["C6", "Horizon mismatch", "Annual vs quarterly mix-up", "Period schema; exclude until aligned", "Q2 scored vs FY guide"],
    ["C7", "Commitment vs guidance", "By 2030 treated as period guide", "Qual / Commitment Record", "Net-zero / medium-term capex"],
    ["D1", "Selective disclosure", "Soft talk before the market", "Out (SEBI PIT); filed quotes only", "Whisper before exchange filing"],
    ["D2", "Inconsistent cadence", "Guide then go quiet", "Cov; not a GCI miss", "Guides only in good years"],
    ["D3", "Asymmetric detail", "Rich upside; thin downside", "Out / IR; GCI on numeric rows", "TAM pages; one line risk"],
    ["D4", "Cherry-picked updates", "Strong ops out; weak withheld", "Metric breadth / tier", "Production out; margin quiet"],
    ["D5", "Safe-harbour overuse", "Disclaimer wraps a number", "Still score if dual-cited number", "8-K safe-harbour block"],
    ["D6", "Transcript vs filing gap", "Call number not in filing", "Dual cite + source verify", "Guide only on webcast"],
    ["E1", "Meet-or-beat real actions", "Cut R&D / delay projects", "Out of GCI (real ERM)", "Discretionary cuts to print beat"],
    ["E2", "Channel stuffing", "QE volume spike then return", "Out / forensic", "Distributor load-in"],
    ["E3", "Litigation conservatism", "Systematic low/wide bands", "Bias/Setting + market profile", "US names wider/lower bands"],
    ["E4", "Comp / KPI gaming", "Guide aligns with bonus only", "A5 + catalog", "Only bonus KPI guided"],
    ["E5", "Reputation theatre", "Chronic small beats as skill", "Bias + v4 beat decay", "Beat by 1c for 20 quarters"],
    ["F1", "Whisper numbers", "Street bar != filed guide", "Out; GCI uses filed guide", "Beat whisper, miss filed guide"],
    ["F2", "Analyst anchoring", "Street adapts to mgmt game", "Out", "Models walk with management"],
    ["F3", "Beat != good delivery", "Large |delta| above band", "v4 beat floor; Range-P; Bias", "Huge beat = weak forecast"],
    ["F4", "Miss asymmetry", "Market punishes small miss", "Documented gamma=1.4 design", "Small miss vs large beat optics"],
    ["F5", "Vacuum after withdrawal", "No replacement guide", "Flag-W + Cov", "Stop-guide year"],
    ["F6", "Cross-metric divergence", "Rev hit; margin miss (same period)", "Profile divergences", "Revenue met; EBITDA missed"],
    ["F7", "Peer incomparability", "Heterogeneous metrics/bases", "Market profiles; no forced rank", "CC growth vs INR revenue"],
    ["F8", "India-specific opacity", "Sparse numeric; deck/call led", "Filing walk; Cov; Qual", "Outlook only in presentation"],
    ["F9", "No-guidance ambiguity", "Silence = discipline or fog", "Cov only; never score as miss", "We do not provide guidance"],
]

BUCKET_COUNTS = {"A Setting": 9, "B Revising": 6, "C Measuring": 7, "D Disclosing": 6, "E Incentives": 5, "F System": 9}

COVERAGE = {
    "GCI headline / gates": 14,
    "Companions / profile": 16,
    "Audit flags": 5,
    "Coverage (not scored)": 4,
    "Out of product scope": 9,
}

ALGORITHMS = [
    ["GCI v4 (published)", "Promise-keeping vs opening band", "F3 beat decay; width floor; dual cite; basis gate"],
    ["Guidance Bias", "Side of midpoint results land on", "A1 sandbag; A2 over-promise; E5 theatre"],
    ["Guidance Setting", "Wide ranges / cleared points", "A3 empty ranges; A1 low-ball clearance"],
    ["Revision Discipline", "Walk-downs / walk-ups", "B1-B2; never rescore final band as GCI"],
    ["Audit flags W/R/D", "Withdrawal / restatement / definition", "B3, C1, C4 governance events"],
    ["Commitment / Qual", "Non-period promises", "A6 fog; C7 by-2030"],
    ["Core v2.4 / Range-P", "Shadow / research proper scores", "A3 width; B1 vintage; no sandbag reward"],
    ["Coverage status", "Silence / no numeric guide", "D2, F8, F9 - not a miss"],
]

# Appendix A — full Pass 1 inventory (verbatim problem list)
APPENDIX_INVENTORY: list[tuple[str, list[tuple[str, str]]]] = [
    (
        "A. How guidance is set",
        [
            ("Sandbagging / low-balling", 'guide below true expectation to "beat"'),
            ("Over-promising", "guide above what management can deliver"),
            ("Wide / empty ranges", 'so wide almost any outcome "hits"'),
            ("False precision", "tight point/range when visibility is poor"),
            ("Metric cherry-picking", "guide the easy metric (revenue), skip the hard one (margins, FCF)"),
            ("Qualitative fog", '"robust demand," "maintain share" with nothing verifiable'),
            ("Hidden assumptions", "FX, tax, share count, buybacks, commodity, macro not stated"),
            ("One-sided bounds", "floors/ceilings that always look met if direction favors management"),
            ("Bundled vs unbundled framing", "bury bad guidance inside a results release"),
        ],
    ),
    (
        "B. How guidance is revised",
        [
            ("Walk-downs", "late cuts so the street is beatable at results"),
            ("Walk-ups", "late raises that reset the bar (or manage optics)"),
            ("Silent withdrawal / dropping a metric", "stop guiding without a clear update"),
            ("Delayed update", "material miss of prior guide, update late or soft"),
            ("Emphasis games", "downplay the revision in the release vs shout a raise"),
            ("Unbundling updates", "change communication form when news is bad"),
        ],
    ),
    (
        "C. Measurement and definition games",
        [
            ("Definition shifts", 'change what "growth," "margin," or "organic" means mid-cycle'),
            ("Basis switches", "GAAP <-> non-GAAP, reported <-> constant currency, organic, ex-items"),
            ("Non-GAAP discretion", 'recurring "one-offs" excluded so adjusted guide is easier'),
            ("Restatements / re-bases", "prior promise no longer comparable to later actual"),
            ("Unit / perimeter tricks", "segment vs consol, India vs global, CC vs INR"),
            ("Horizon mismatch", "annual guide scored against quarterly, or vice versa"),
            ("Commitment vs guidance mix-up", 'aspirational "by 2030" treated like period guidance'),
        ],
    ),
    (
        "D. Disclosure and fairness",
        [
            ("Selective disclosure", "soft talk to analysts/IIs before the market"),
            ("Inconsistent cadence", "guide some years, go quiet when outlook is bad"),
            ("Asymmetric detail", "rich upside narrative, thin downside/risk disclosure"),
            ("Cherry-picked voluntary updates", "strong ops metrics out, weak ones withheld"),
            ("Safe-harbour overuse", "language that looks like a promise but disclaims everything"),
            ("Transcript vs filing gap", "number on the call, weak or no exchange filing"),
        ],
    ),
    (
        "E. Incentive / real-economy distortions",
        [
            ("Meet-or-beat pressure", "real actions (cut R&D, delay projects, pull-forward sales) to hit the number"),
            ("Quarter-end channel stuffing / discounting", "especially for guiders"),
            ("Litigation-driven conservatism", "guide pessimistic to avoid lawsuit risk, not to inform"),
            ("Compensation / KPI gaming", "guide and manage to bonus metrics"),
            ("Reputation theatre", 'chronic small beats sold as "credibility"'),
        ],
    ),
    (
        "F. Market / analyst / investor system effects",
        [
            ("Whisper numbers", "unofficial bar that differs from published guide"),
            ("Analyst anchoring", "street adapts to management's game, not fundamentals"),
            ("Beat != good delivery", "large beat can mean bad forecast, not strong execution"),
            ("Miss asymmetry", "small miss punished harder than large beat rewarded -> more sandbagging"),
            ("Information vacuum after withdrawal", "higher volatility, wider spreads, more dispersion"),
            ("Cross-metric divergence", 'revenue "hit," margins miss (or reverse) in the same period'),
            ("Peer incomparability", "different metrics, bases, and horizons across the sector"),
            ("India-specific opacity", "sparse formal numeric guidance; outlook buried in presentations/calls"),
            ("No-guidance policy ambiguity", "silence can mean discipline or loss of visibility"),
        ],
    ),
]

# Appendix B — full Pass 2 evidence narrative
APPENDIX_EVIDENCE: list[tuple[str, list[str]]] = [
    (
        "1. Expectations management is the core pathology",
        [
            "Decades of accounting research treat public guidance as a tool to shape the consensus, not only to inform:",
            "Matsumoto (2002); Richardson, Teoh & Wysocki (2004); Cotter, Tuna & Wysocki (2006) - firms walk expectations down to beatable levels.",
            "Bartov, Givoly & Hayn (2002) - markets reward meet-or-beat; that reward creates a standing incentive to low-ball.",
            "Bernhardt & Campello - late downward forecast revisions raise the chance of a positive surprise; investors still get misled even though the price hit from the walk-down often exceeds the later beat premium.",
            'Post-Reg FD work shows pessimistic public guidance (not only private whisper) is used to dampen analysts; silence is sometimes misclassified as "management."',
            'Implication: a "beat" is not proof of good forecasting. Persistent beats are bias.',
        ],
    ),
    (
        "2. Sandbagging and range design are strategic",
        [
            "After Reg FD, range forecasts are used strategically: true expectation often sits near the upper bound (Ciconte et al. / litigation-MEF reviews).",
            "Precision falls with larger surprise and with bad news (Choi / Baginski-style precision literature): managers widen or soften when liability or uncertainty rises.",
            'Baginski, Conrad & Hassell (1993) - more precise forecasts move prices more; wide ranges throw away information while looking "honest."',
            "CiteAlpha's own methodology research finds the same gaming vector: rules that forgive beats or reward wide bands pay companies to low-ball or widen.",
        ],
    ),
    (
        "3. Withdrawal and \"obligation to update\" change the game",
        [
            'Wharton work on annual guidance ("Guiding in the Face of an Obligation to Update") finds that when prior guidance is materially wrong, many firms change communication form: re-emphasize, unbundle, or fully withdraw ("do not rely on prior guide") without a replacement. Withdrawals associate with worse returns, higher volatility, and wider bid-ask spreads than clean updates.',
            "COVID-era RASt study: withdrawals often track uncertainty/litigation, not just weak current earnings - but the market still faces an information hole (volume and analyst dispersion spike).",
            "Houston, Lev & Tucker; Chen, Matsumoto & Rajgopal - firms that stop guiding often had weak prior performance; the information environment deteriorates after. Silent drop of a guided metric is a governance signal, not a free pass.",
        ],
    ),
    (
        "4. Real costs: managers sacrifice value to hit the number",
        [
            "Graham, Harvey & Rajgopal (2005) survey: large majorities would cut discretionary spend (R&D, ads, maintenance) and many would delay a value-creating project to meet earnings benchmarks. Guidance and consensus targets are not paper problems - they distort real investment.",
        ],
    ),
    (
        "5. Litigation and regulation reshape the bias, they don't remove it",
        [
            "Higher litigation risk -> more conservative / bad-news forecasts, mixed effects on frequency and precision (Brown / Cao-Narayanamoorthy / reviews).",
            "US has PSLRA safe harbour; managers still game form (ranges, timing, bundling).",
            "India (SEBI): numeric guidance is voluntary, but once given it is UPSI-sensitive. PIT forbids selective soft guidance to analysts; LODR Reg 30/46 force public filing of material outlook and call transcripts. Legal500 notes cherry-picked voluntary quarterly updates can still be misleading under PFUTP / Section 12A. No US-style forward-looking safe harbour culture -> fewer hard numbers, more qualitative and presentation-based guidance, which is harder to audit and easier to walk away from.",
        ],
    ),
    (
        "6. Non-GAAP and metric redefinition",
        [
            "SEC MD&A guidance: metrics need definition, use-case, assumptions, and disclosure of methodology changes. Academic work on non-GAAP revenue guidance (organic / CC) finds it can help analysts - but organic guidance especially can boost optimism after misses, i.e. perception management via definition flexibility.",
        ],
    ),
    (
        "7. Credibility is learned - and fragile",
        [
            "Hutton & Stocken; Williams; Mercer; Rogers & Stocken - markets and analysts weight forecasts by prior accuracy and detectability of bias. Bias is more aggressive when hard to detect. That is why a multi-year, dual-cited delivery record matters more than one quarter's \"beat.\"",
        ],
    ),
    (
        "8. How CiteAlpha already maps the problem space",
        [
            'The product separates questions that people usually mash into one "guidance quality" slogan. See the product map table in this appendix.',
        ],
    ),
]

APPENDIX_PRODUCT_MAP = [
    ["Did they deliver the promise?", "GCI headline (promise-keeping)"],
    ["Systematic above/below?", "Guidance Bias companion"],
    ["Wide ranges / chronic large beats?", "Guidance Setting"],
    ["Walk-downs, revision patterns", "Revision Discipline / walk_down labels"],
    ["Withdrawals, definition shifts, restatements", "Analyst-set audit flags (-15 / -10)"],
    ["Multi-year commitments", "Qual / Commitment Delivery"],
    ["No guidance", "Not scored (not punished)"],
]

APPENDIX_BOTTOM = (
    "Company guidance fails investors less often because of a single \"wrong number,\" and more often "
    "because of incentive-compatible design: set low or wide, walk down late, redefine the metric, drop it "
    "when inconvenient, or sacrifice real investment to protect the beat narrative. Academic evidence is "
    "strongest on expectations management, meet-or-beat rewards, withdrawal costs, and real earnings "
    "management; India adds a layer of voluntary + qualitative + UPSI-constrained disclosure that makes "
    "the same games quieter and harder to cite."
)

RANGE_P_PARAMS = [
    ["alpha (interval)", "0.2", "Width charge alpha/2 = 0.1; punishes empty ranges (A3)"],
    ["points_per_unit c", "12.5", "Comparable distance cost across metrics (A1/A2/F3)"],
    ["units", "pp or % of midpoint", "Growth/margin in pp; amounts as % of guided midpoint"],
    ["growth_floor_pp", "5", "Stability on low growth guides"],
    ["vintage", "opening only", "Blocks walk-down gaming of final band (B1)"],
    ["half-life h", "3 periods", "Multi-year credibility weight"],
    ["evidence weight", "min(n, 5)", "Limits thin-metric cherry-pick (A5)"],
    ["min periods in composite", "2", "Single-period = context only"],
]

V4_PARAMS = [
    ["GCI_ALPHA", "0.35", "Decay rate of normalised distance"],
    ["GCI_BETA", "1.25", "Decay shape"],
    ["GCI_GAMMA_MISS", "1.4", "Misses harsher than beats"],
    ["GCI_BEAT_FLOOR", "60", "Large beat is not a perfect score (F3)"],
    ["RATE_FLOOR_PP", "0.10", "Anti false precision (A4)"],
    ["Audit W/R/D", "-15 / -15 / -10", "Withdrawal, restatement, definition (analyst-set)"],
]

DIAGNOSTIC_ROWS = [
    ["High GCI + many exceeded + Bias high + Setting clearance", "A1 sandbag / E5 theatre / F3"],
    ["High GCI + met + Setting wide_range", "A3 empty ranges (GCI can look fine)"],
    ["Low GCI + many missed + Bias low", "A2 over-promise"],
    ["Opening vs final diverge; RevDisc walk_down", "B1 walk-down"],
    ["Flag-W or metric dropped + coverage", "B3 / F5 withdrawal"],
    ["Flag-D or basis unscored rows", "C1 / C2 definition or basis"],
    ["Flag-R", "C4 restatement"],
    ["Thin metrics_scored / context-only hard metrics", "A5 cherry-picking"],
    ["Profile divergences non-empty", "F6 cross-metric"],
    ["No GCI + coverage sentence", "F8 / F9 / D2 silence - not a miss"],
]


def make_charts() -> dict[str, Path]:
    ASSETS.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    # fig1 buckets
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    labels = list(BUCKET_COUNTS.keys())
    vals = list(BUCKET_COUNTS.values())
    colors = ["#1f4e79", "#2e75b6", "#5b9bd5", "#9dc3e6", "#c65911", "#833c0c"]
    bars = ax.bar(labels, vals, color=colors, edgecolor="white", width=0.7)
    ax.set_ylabel("Inventory items")
    ax.set_title("Pass 1 — Problems by bucket")
    ax.set_ylim(0, max(vals) + 2)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.15, str(v), ha="center", va="bottom", fontsize=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    p1 = ASSETS / "fig1_problem_buckets.png"
    fig.savefig(p1, dpi=160)
    plt.close(fig)
    paths["fig1"] = p1

    # fig2 coverage
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    labs = list(COVERAGE.keys())
    vs = list(COVERAGE.values())
    cols = ["#1f4e79", "#548235", "#c00000", "#7f7f7f", "#595959"]
    ax.barh(labs[::-1], vs[::-1], color=cols[::-1], edgecolor="white")
    ax.set_xlabel("Problems primarily handled here (approx.)")
    ax.set_title("Where CiteAlpha maps the inventory")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i, v in enumerate(vs[::-1]):
        ax.text(v + 0.2, i, str(v), va="center", fontsize=10)
    fig.tight_layout()
    p2 = ASSETS / "fig2_product_coverage.png"
    fig.savefig(p2, dpi=160)
    plt.close(fig)
    paths["fig2"] = p2

    # fig3 algorithm roles (grouped bars conceptual)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    questions = [
        "Deliver\npromise?",
        "Sandbag\nbias?",
        "Empty\nrange?",
        "Walk\ndown?",
        "Withdraw /\nredefine?",
        "No\nguidance?",
    ]
    surfaces = ["GCI v4", "Bias+Setting", "Setting/Range-P", "RevDisc", "Flags", "Coverage"]
    x = range(len(questions))
    ax.bar(x, [1] * len(questions), color=["#1f4e79", "#548235", "#548235", "#2e75b6", "#c00000", "#7f7f7f"])
    ax.set_xticks(list(x))
    ax.set_xticklabels(questions, fontsize=8)
    ax.set_yticks([])
    for i, s in enumerate(surfaces):
        ax.text(i, 0.5, s, ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax.set_title("One question per surface — do not mash into one slogan")
    ax.set_ylim(0, 1.15)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()
    p3 = ASSETS / "fig3_algorithm_roles.png"
    fig.savefig(p3, dpi=160)
    plt.close(fig)
    paths["fig3"] = p3

    # fig4 evidence themes
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    themes = [
        "Expectations\nmanagement",
        "Range /\nsandbag design",
        "Withdrawal\ncosts",
        "Real ERM\n(GHR 2005)",
        "Litigation /\nSEBI India",
        "Credibility\nlearning",
    ]
    impact = [5, 4, 4, 3, 4, 5]  # relative product weight (illustrative)
    ax.plot(themes, impact, marker="o", color="#1f4e79", linewidth=2, markersize=8)
    ax.fill_between(range(len(themes)), impact, alpha=0.15, color="#1f4e79")
    ax.set_ylabel("Product design weight (illustrative)")
    ax.set_title("Pass 2 — Evidence themes that shape CiteAlpha design")
    ax.set_ylim(0, 6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    p4 = ASSETS / "fig4_evidence_map.png"
    fig.savefig(p4, dpi=160)
    plt.close(fig)
    paths["fig4"] = p4

    # fig5 diagnostic flow (text boxes as bars)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    steps = [
        "1 Coverage\n(silence?)",
        "2 GCI + tier\n+ row labels",
        "3 Bias /\nSetting",
        "4 RevDisc /\nVisibility",
        "5 Flags W/R/D\n+ divergences",
        "6 Pattern\ncall",
    ]
    cols = ["#7f7f7f", "#1f4e79", "#548235", "#2e75b6", "#c00000", "#833c0c"]
    ax.barh(range(len(steps))[::-1], [1] * len(steps), color=cols, edgecolor="white", height=0.7)
    for i, s in enumerate(steps):
        ax.text(0.5, len(steps) - 1 - i, s, ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax.set_xlim(0, 1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Find problems from a calculated GCI — read the stack, not the scalar")
    for sp in ("top", "right", "left", "bottom"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    p5 = ASSETS / "fig5_diagnostic_flow.png"
    fig.savefig(p5, dpi=160)
    plt.close(fig)
    paths["fig5"] = p5

    return paths


class PDF(FPDF):
    def cell(self, *args, **kwargs):  # type: ignore[override]
        if len(args) >= 3 and isinstance(args[2], str):
            args = (args[0], args[1], _t(args[2]), *args[3:])
        if "text" in kwargs and isinstance(kwargs["text"], str):
            kwargs["text"] = _t(kwargs["text"])
        if "txt" in kwargs and isinstance(kwargs["txt"], str):
            kwargs["txt"] = _t(kwargs["txt"])
        return super().cell(*args, **kwargs)

    def multi_cell(self, *args, **kwargs):  # type: ignore[override]
        if len(args) >= 3 and isinstance(args[2], str):
            args = (args[0], args[1], _t(args[2]), *args[3:])
        elif "text" in kwargs and isinstance(kwargs["text"], str):
            kwargs["text"] = _t(kwargs["text"])
        elif "txt" in kwargs and isinstance(kwargs["txt"], str):
            kwargs["txt"] = _t(kwargs["txt"])
        return super().multi_cell(*args, **kwargs)

    def header(self) -> None:
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(90, 90, 90)
        self.cell(0, 6, "CiteAlpha - Guidance problems, evidence, GCI algorithms (5 Dec 2026)", align="L")
        self.ln(8)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(
            0,
            8,
            f"Page {self.page_no()}/{{nb}}  -  Research only; not investment advice; companions do not move GCI",
            align="C",
        )

    def h1(self, text: str) -> None:
        self.set_font("Helvetica", "B", 15)
        self.set_text_color(20, 20, 20)
        self.multi_cell(0, 7, _t(text))
        self.ln(2)

    def h2(self, text: str) -> None:
        self.ln(2)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(20, 20, 20)
        self.multi_cell(0, 6, _t(text))
        self.ln(1)

    def h3(self, text: str) -> None:
        self.ln(1)
        self.set_font("Helvetica", "B", 9.5)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 5, _t(text))
        self.ln(0.5)

    def body(self, text: str) -> None:
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 4.5, _t(text))
        self.ln(1)

    def bullet(self, text: str) -> None:
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 4.5, _t(f"- {text}"))
        self.ln(0.3)

    def _row_height(self, cells: list[str], col_w: list[float], bold: bool) -> float:
        line_h = 3.6
        self.set_font("Helvetica", "B" if bold else "", 6 if not bold else 6.5)
        tallest = line_h
        for i, text in enumerate(cells):
            w = col_w[i] - 1
            if w <= 0:
                continue
            cw = 1.35 if not bold else 1.45
            chars = max(1, int(w / cw))
            lines = max(1, (len(text) + chars - 1) // chars)
            tallest = max(tallest, lines * line_h)
        return tallest + 0.3

    def table(self, headers: list[str], rows: list[list[str]], col_w: list[float] | None = None) -> None:
        usable = self.w - self.l_margin - self.r_margin
        if col_w is None:
            col_w = [usable / len(headers)] * len(headers)
        line_h = 3.6
        row_h = self._row_height(headers, col_w, bold=True)
        if self.get_y() + row_h > self.h - 20:
            self.add_page()
        y = self.get_y()
        x = self.l_margin
        self.set_fill_color(31, 78, 121)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.set_xy(x, y)
            self.set_font("Helvetica", "B", 6.5)
            self.multi_cell(col_w[i], line_h, h, border=1, fill=True)
            x += col_w[i]
        self.set_y(y + row_h)
        self.set_text_color(30, 30, 30)
        for r_i, row in enumerate(rows):
            row_h = self._row_height(row, col_w, bold=False)
            if self.get_y() + row_h > self.h - 20:
                self.add_page()
            y = self.get_y()
            x = self.l_margin
            fill = r_i % 2 == 1
            if fill:
                self.set_fill_color(242, 246, 250)
            for i, cell in enumerate(row):
                self.set_xy(x, y)
                self.set_font("Helvetica", "", 5.8)
                self.multi_cell(col_w[i], line_h, cell, border=1, fill=fill)
                x += col_w[i]
            self.set_y(y + row_h)

    def image_fig(self, path: Path, w: float = 180) -> None:
        if self.get_y() + 70 > self.h - 18:
            self.add_page()
        self.image(str(path), w=w)
        self.ln(2)


def build_pdf(charts: dict[str, Path]) -> None:
    pdf = PDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_page()

    pdf.h1("When company guidance fails investors")
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(0, 5, "Problems, academic evidence, CiteAlpha taxonomy, and GCI algorithms")
    pdf.ln(1)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.multi_cell(
        0,
        4.5,
        "CiteAlpha (Ocotillo Innovation Private Limited) · 5 December 2026\n"
        "Research and methodology map. Does not move published GCI levels.\n"
        "Companion indexes stay descriptive. Audit flags stay analyst-set.\n"
        "Factual research for Indian equity desks. Not investment advice. Not Buy/Hold/Sell.",
    )
    pdf.ln(2)

    pdf.h2("1. Summary")
    pdf.body(
        "Guidance fails investors less often because of a single wrong number, and more often because of "
        "incentive-compatible design: set low or wide, walk down late, redefine the metric, drop it when "
        "inconvenient, or sacrifice real investment to protect the beat narrative."
    )
    pdf.body(
        "CiteAlpha separates questions people usually mash into one guidance-quality slogan: GCI headline "
        "(promise-keeping), Guidance Bias, Guidance Setting, Revision Discipline, analyst-set audit flags, "
        "Commitment Delivery / Qual, and coverage for no-guidance (not punished)."
    )
    pdf.table(
        ["Question", "Where it lives"],
        [
            ["Did they deliver the promise?", "GCI headline"],
            ["Systematic above/below?", "Guidance Bias companion"],
            ["Wide ranges / chronic large beats?", "Guidance Setting"],
            ["Walk-downs / revision patterns?", "Revision Discipline + walk labels"],
            ["Withdrawals / definition / restatement?", "Audit flags (-15 / -10)"],
            ["Multi-year commitments?", "Qual / Commitment Delivery"],
            ["No guidance?", "Coverage reason (not scored)"],
        ],
        [70, 100],
    )

    pdf.h2("2. Pass 1 — Inventory (six buckets)")
    pdf.image_fig(charts["fig1"])
    pdf.body(
        "A Setting (9): sandbagging, over-promising, empty ranges, false precision, cherry-picking, "
        "qualitative fog, hidden assumptions, one-sided bounds, bundled framing."
    )
    pdf.body(
        "B Revising (6): walk-downs, walk-ups, silent withdrawal, delayed update, emphasis games, unbundling."
    )
    pdf.body(
        "C Measuring (7): definition shifts, basis switches, non-GAAP discretion, restatements, perimeter "
        "tricks, horizon mismatch, commitment vs guidance mix-up."
    )
    pdf.body(
        "D Disclosing (6): selective disclosure, inconsistent cadence, asymmetric detail, cherry-picked "
        "updates, safe-harbour overuse, transcript vs filing gap."
    )
    pdf.body(
        "E Incentives (5): meet-or-beat real actions, channel stuffing, litigation conservatism, comp gaming, "
        "reputation theatre."
    )
    pdf.body(
        "F System (9): whispers, analyst anchoring, beat != delivery, miss asymmetry, withdrawal vacuum, "
        "cross-metric divergence, peer incomparability, India opacity, no-guidance ambiguity."
    )

    pdf.h2("3. Pass 2 — Evidence (compressed)")
    pdf.image_fig(charts["fig4"])
    pdf.bullet("Expectations management (Matsumoto; Richardson et al.; Cotter et al.; Bartov et al.): walk-downs and meet-or-beat rewards; a beat is not proof of good forecasting.")
    pdf.bullet("Range design (Ciconte; Baginski et al.): true expectation near upper bound; wide ranges look honest while throwing away information.")
    pdf.bullet("Withdrawal / obligation to update (Wharton; Houston-Lev-Tucker; Chen-Matsumoto-Rajgopal): form changes and silence hurt the information environment.")
    pdf.bullet("Real costs (Graham-Harvey-Rajgopal 2005): managers cut R&D / delay projects to hit benchmarks.")
    pdf.bullet("India (SEBI PIT / LODR): voluntary numeric guide, UPSI-sensitive once given; more qualitative and presentation-led guidance.")
    pdf.bullet("Credibility learning (Hutton-Stocken; Rogers-Stocken): multi-year dual-cited records beat one-quarter optics.")

    pdf.h2("4. Product coverage map")
    pdf.image_fig(charts["fig2"])
    pdf.image_fig(charts["fig3"])

    pdf.h2("5. CiteAlpha-facing taxonomy")
    pdf.body("problem -> detection signal -> companion/flag/algorithm -> example pattern")
    pdf.table(
        ["Id", "Problem", "Detection signal", "Companion / flag / algo", "Example pattern"],
        TAXONOMY,
        [10, 32, 48, 45, 45],
    )

    pdf.add_page()
    pdf.h2("6. GCI algorithms that handle these problems well")
    pdf.body(
        "Design principle: one question per score. Do not blend delivery, bias, width gaming, and revision "
        "theatre into a single headline."
    )
    pdf.table(
        ["Algorithm / surface", "Answers", "Primary problems handled"],
        ALGORITHMS,
        [42, 55, 83],
    )
    pdf.h3("6.1 Published GCI v4 strengths")
    pdf.bullet("Large beats decay toward 60 (F3) — crushing the guide is not a perfect score.")
    pdf.bullet("Width floor v4.2 reduces false precision (A4).")
    pdf.bullet("Basis/unit/scope mismatch leaves the row unscored (C2/C5).")
    pdf.bullet("Dual citation + source verify gates transcript-only numbers (D6).")
    pdf.bullet("Analyst-set withdrawal / restatement / definition flags (B3/C1/C4).")
    pdf.bullet("Silence and no-guidance are coverage, never a miss (F9/D2).")
    pdf.h3("6.2 Known gap and companions")
    pdf.body(
        "GAP-18: a wide range that always mets can still score well on v4. Guidance Setting and research "
        "Range-P / Core width terms sit beside the headline. Bias and Setting never feed the published GCI."
    )
    pdf.h3("6.3 Anti-gaming checklist for future rulesets")
    pdf.bullet("No sandbag reward when true mean sits above a lowered guide.")
    pdf.bullet("No empty-range reward when width doubles at fixed honesty.")
    pdf.bullet("Opening band is the scored promise; final revision is Revision Discipline.")
    pdf.bullet("Signed direction stays in Bias, not the headline.")
    pdf.bullet("Governance events stay discrete flags.")
    pdf.bullet("India silence is never a miss.")
    pdf.bullet("Promotion only via gate 8 + ledger + changelog (index-integrity).")

    pdf.h2("7. Best algorithm stack and parameters")
    pdf.body(
        "One number cannot cover buckets A-F. Reinvented headline: GCI Integrity v1 (Range-P locked on the "
        "opening band; shadow gci_integrity_v1 until gate 8). Classic v4 stays published. Companions, "
        "analyst-set flags, and coverage form the Integrity Stack for diagnosis."
    )
    pdf.h3("7.1 GCI Integrity / Range-P parameters (shadow until gate 8)")
    pdf.table(
        ["Parameter", "Default", "Why (problems hit)"],
        RANGE_P_PARAMS,
        [42, 38, 90],
    )
    pdf.h3("7.2 Classic v4 parameters (published today)")
    pdf.table(
        ["Parameter", "Value", "Role"],
        V4_PARAMS,
        [42, 38, 90],
    )
    pdf.body(
        "v4 GAP-18: empty ranges can still score well - keep Guidance Setting (or Range-P width charge) "
        "beside the headline. Whispers, selective disclosure, and real earnings management stay out of GCI."
    )

    pdf.h2("8. How to find these problems from a calculated GCI")
    pdf.image_fig(charts["fig5"])
    pdf.body(
        "Do not diagnose from the scalar alone. Sequence: coverage -> tier -> row labels "
        "(met / exceeded / missed / dropped) -> Bias / Setting -> RevDisc / Visibility -> flags + divergences."
    )
    pdf.table(
        ["Observation on the dossier", "Likely problems"],
        DIAGNOSTIC_ROWS,
        [100, 70],
    )
    pdf.bullet("High GCI is not proof of good forecasting - check Bias and Setting for sandbag / empty range.")
    pdf.bullet("No GCI with a coverage sentence is silence or India opacity - never read it as a miss.")
    pdf.bullet("Always score the opening band; use RevDisc to prove walk-downs without rewriting the headline.")

    pdf.h2("9. Bottom line")
    pdf.body(
        "Incentive-compatible design - not one wrong number - is the failure mode. CiteAlpha's defensible "
        "answer is a separated stack: dual-cited promise-keeping GCI, bias and setting companions, revision "
        "discipline, analyst-set governance flags, and a Commitment Record for non-period promises - with "
        "India coverage that refuses to punish silence."
    )

    _append_pdf_appendix(pdf)
    pdf.output(str(PDF_OUT))


def _append_pdf_appendix(pdf: PDF) -> None:
    pdf.add_page()
    pdf.h1("Appendix")
    pdf.body(
        "Full source text for Pass 1 (inventory of problems when companies provide guidance) and "
        "Pass 2 (deep research - what the evidence says). The main body compresses this material; "
        "this appendix keeps the complete wording for methodology and IR use."
    )

    pdf.h2("Appendix A — Inventory of problems when companies provide guidance")
    pdf.body(
        "Problems fall into six buckets: setting, revising, measuring, disclosing, incentives, and system effects."
    )
    for section, items in APPENDIX_INVENTORY:
        pdf.h3(section)
        for name, detail in items:
            pdf.bullet(f"{name} - {detail}")

    pdf.h2("Appendix B — Pass 2: Deep research (what the evidence says)")
    for section, paras in APPENDIX_EVIDENCE:
        pdf.h3(section)
        for i, p in enumerate(paras):
            if i == 0 and not p.endswith(":"):
                pdf.body(p)
            elif p.endswith(":") or i == 0:
                pdf.body(p)
            else:
                pdf.bullet(p)

    pdf.h3("Product map (from section 8)")
    pdf.table(
        ["Problem cluster", "Where it lives"],
        APPENDIX_PRODUCT_MAP,
        [85, 85],
    )
    pdf.h3("Bottom line (Pass 2)")
    pdf.body(APPENDIX_BOTTOM)


def _set_cell_shading(cell, fill_hex: str) -> None:
    """Light header shading via cell properties."""
    from docx.oxml import OxmlElement

    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill_hex)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def _add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for p in hdr[i].paragraphs:
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(8)
                run.font.color.rgb = RGBColor(255, 255, 255)
        _set_cell_shading(hdr[i], "1F4E79")
    for r_i, row in enumerate(rows):
        cells = table.rows[r_i + 1].cells
        for i, val in enumerate(row):
            cells[i].text = val
            for p in cells[i].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(7)
            if r_i % 2 == 1:
                _set_cell_shading(cells[i], "F2F6FA")
    doc.add_paragraph("")


def build_docx(charts: dict[str, Path]) -> None:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)

    title = doc.add_heading("When company guidance fails investors", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    sub = doc.add_paragraph(
        "Problems, academic evidence, CiteAlpha taxonomy, and GCI algorithms"
    )
    sub.runs[0].italic = True
    meta = doc.add_paragraph(
        "CiteAlpha (Ocotillo Innovation Private Limited) · 5 December 2026\n"
        "Research and methodology map. Does not move published GCI levels. "
        "Companion indexes stay descriptive. Audit flags stay analyst-set. "
        "Not investment advice. Not Buy/Hold/Sell."
    )
    meta.runs[0].font.size = Pt(9)

    doc.add_heading("1. Summary", level=1)
    doc.add_paragraph(
        "Guidance fails investors less often because of a single wrong number, and more often because of "
        "incentive-compatible design: set low or wide, walk down late, redefine the metric, drop it when "
        "inconvenient, or sacrifice real investment to protect the beat narrative."
    )
    doc.add_paragraph(
        "CiteAlpha separates questions usually mashed into one “guidance quality” slogan."
    )
    _add_table(
        doc,
        ["Question", "Where it lives"],
        [
            ["Did they deliver the promise?", "GCI headline"],
            ["Systematic above/below?", "Guidance Bias companion"],
            ["Wide ranges / chronic large beats?", "Guidance Setting"],
            ["Walk-downs / revision patterns?", "Revision Discipline + walk labels"],
            ["Withdrawals / definition / restatement?", "Audit flags (−15 / −10)"],
            ["Multi-year commitments?", "Qual / Commitment Delivery"],
            ["No guidance?", "Coverage reason (not scored)"],
        ],
    )

    doc.add_heading("2. Pass 1 — Inventory (six buckets)", level=1)
    doc.add_picture(str(charts["fig1"]), width=Inches(6.2))
    doc.add_paragraph(
        "A Setting (9) · B Revising (6) · C Measuring (7) · D Disclosing (6) · E Incentives (5) · F System (9). "
        "Full item definitions are in the companion markdown and the taxonomy table below."
    )

    doc.add_heading("3. Pass 2 — Evidence", level=1)
    doc.add_picture(str(charts["fig4"]), width=Inches(6.2))
    for b in [
        "Expectations management (Matsumoto; Richardson et al.; Cotter et al.; Bartov et al.): walk-downs and meet-or-beat rewards; a beat is not proof of good forecasting.",
        "Range design (Ciconte; Baginski et al.): true expectation near upper bound; wide ranges look honest while discarding information.",
        "Withdrawal / obligation to update (Wharton; Houston–Lev–Tucker; Chen–Matsumoto–Rajgopal): form changes and silence hurt the information environment.",
        "Real costs (Graham–Harvey–Rajgopal 2005): managers cut R&D / delay projects to hit benchmarks.",
        "India (SEBI PIT / LODR): voluntary numeric guide, UPSI-sensitive once given; more qualitative and presentation-led guidance.",
        "Credibility learning (Hutton–Stocken; Rogers–Stocken): multi-year dual-cited records beat one-quarter optics.",
    ]:
        doc.add_paragraph(b, style="List Bullet")

    doc.add_heading("4. Product coverage map", level=1)
    doc.add_picture(str(charts["fig2"]), width=Inches(6.2))
    doc.add_picture(str(charts["fig3"]), width=Inches(6.2))

    doc.add_heading("5. CiteAlpha-facing taxonomy", level=1)
    doc.add_paragraph("problem → detection signal → companion/flag/algorithm → example pattern")
    _add_table(
        doc,
        ["Id", "Problem", "Detection signal", "Companion / flag / algo", "Example pattern"],
        TAXONOMY,
    )

    doc.add_heading("6. GCI algorithms that handle these problems well", level=1)
    doc.add_paragraph(
        "Design principle: one question per score. Do not blend delivery, bias, width gaming, and revision "
        "theatre into a single headline."
    )
    _add_table(
        doc,
        ["Algorithm / surface", "Answers", "Primary problems handled"],
        ALGORITHMS,
    )
    doc.add_heading("6.1 Published GCI v4 strengths", level=2)
    for b in [
        "Large beats decay toward 60 (F3) — crushing the guide is not a perfect score.",
        "Width floor v4.2 reduces false precision (A4).",
        "Basis/unit/scope mismatch leaves the row unscored (C2/C5).",
        "Dual citation + source verify gates transcript-only numbers (D6).",
        "Analyst-set withdrawal / restatement / definition flags (B3/C1/C4).",
        "Silence and no-guidance are coverage, never a miss (F9/D2).",
    ]:
        doc.add_paragraph(b, style="List Bullet")
    doc.add_heading("6.2 Known gap and companions", level=2)
    doc.add_paragraph(
        "GAP-18: a wide range that always mets can still score well on v4. Guidance Setting and research "
        "Range-P / Core width terms sit beside the headline. Bias and Setting never feed the published GCI."
    )
    doc.add_heading("6.3 Anti-gaming checklist for future rulesets", level=2)
    for b in [
        "No sandbag reward when true mean sits above a lowered guide.",
        "No empty-range reward when width doubles at fixed honesty.",
        "Opening band is the scored promise; final revision is Revision Discipline.",
        "Signed direction stays in Bias, not the headline.",
        "Governance events stay discrete flags.",
        "India silence is never a miss.",
        "Promotion only via gate 8 + ledger + changelog (index-integrity).",
    ]:
        doc.add_paragraph(b, style="List Bullet")

    doc.add_heading("7. Best algorithm stack and parameters", level=1)
    doc.add_paragraph(
        "One number cannot cover buckets A–F. Best handling is a separated stack: proper-range headline "
        "(Range-P research winner; Classic v4 published until gate 8), companions, analyst-set flags, "
        "and coverage for silence."
    )
    doc.add_heading("7.1 Range-P parameters (recommended headline; shadow until gate 8)", level=2)
    _add_table(doc, ["Parameter", "Default", "Why (problems hit)"], RANGE_P_PARAMS)
    doc.add_heading("7.2 Classic v4 parameters (published today)", level=2)
    _add_table(doc, ["Parameter", "Value", "Role"], V4_PARAMS)
    doc.add_paragraph(
        "v4 GAP-18: empty ranges can still score well — keep Guidance Setting (or Range-P width charge) "
        "beside the headline. Whispers, selective disclosure, and real earnings management stay out of GCI."
    )

    doc.add_heading("8. How to find these problems from a calculated GCI", level=1)
    doc.add_picture(str(charts["fig5"]), width=Inches(6.2))
    doc.add_paragraph(
        "Do not diagnose from the scalar alone. Sequence: coverage → tier → row labels "
        "(met / exceeded / missed / dropped) → Bias / Setting → RevDisc / Visibility → flags + divergences."
    )
    _add_table(doc, ["Observation on the dossier", "Likely problems"], DIAGNOSTIC_ROWS)
    for b in [
        "High GCI is not proof of good forecasting — check Bias and Setting for sandbag / empty range.",
        "No GCI with a coverage sentence is silence or India opacity — never read it as a miss.",
        "Always score the opening band; use RevDisc to prove walk-downs without rewriting the headline.",
    ]:
        doc.add_paragraph(b, style="List Bullet")

    doc.add_heading("9. Bottom line", level=1)
    doc.add_paragraph(
        "Incentive-compatible design — not one wrong number — is the failure mode. CiteAlpha’s defensible "
        "answer is a separated stack: dual-cited promise-keeping GCI, bias and setting companions, revision "
        "discipline, analyst-set governance flags, and a Commitment Record for non-period promises — with "
        "India coverage that refuses to punish silence."
    )

    _append_docx_appendix(doc)
    doc.save(str(DOCX_OUT))


def _append_docx_appendix(doc: Document) -> None:
    doc.add_page_break()
    doc.add_heading("Appendix", level=1)
    doc.add_paragraph(
        "Full source text for Pass 1 (inventory of problems when companies provide guidance) and "
        "Pass 2 (deep research — what the evidence says). The main body compresses this material; "
        "this appendix keeps the complete wording for methodology and IR use."
    )

    doc.add_heading("Appendix A — Inventory of problems when companies provide guidance", level=1)
    doc.add_paragraph(
        "Problems fall into six buckets: setting, revising, measuring, disclosing, incentives, and system effects."
    )
    for section, items in APPENDIX_INVENTORY:
        doc.add_heading(section, level=2)
        for name, detail in items:
            doc.add_paragraph(f"{name} — {detail}", style="List Bullet")

    doc.add_heading("Appendix B — Pass 2: Deep research (what the evidence says)", level=1)
    for section, paras in APPENDIX_EVIDENCE:
        doc.add_heading(section, level=2)
        for i, p in enumerate(paras):
            if i == 0 or p.endswith(":"):
                doc.add_paragraph(p)
            else:
                doc.add_paragraph(p, style="List Bullet")

    doc.add_heading("Product map (from section 8)", level=2)
    _add_table(doc, ["Problem cluster", "Where it lives"], APPENDIX_PRODUCT_MAP)
    doc.add_heading("Bottom line (Pass 2)", level=2)
    doc.add_paragraph(APPENDIX_BOTTOM)


def main() -> None:
    charts = make_charts()
    build_pdf(charts)
    build_docx(charts)
    print(f"Wrote {PDF_OUT}")
    print(f"Wrote {DOCX_OUT}")
    for k, p in charts.items():
        print(f"  {k}: {p}")


if __name__ == "__main__":
    main()
