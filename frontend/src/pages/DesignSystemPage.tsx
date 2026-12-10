import { useState } from "react";
import { Link } from "react-router-dom";
import ChangeChip, { ChangeTriple } from "../components/ChangeChip";
import QualityBadge from "../components/QualityBadge";
import ScoreReveal from "../components/ScoreReveal";
import TierBadge from "../components/TierBadge";
import Toast from "../components/Toast";
import { LEGAL_ENTITY, PRODUCT_NAME } from "../lib/legal";

const COLOR_SWATCHES: { token: string; varName: string; note: string }[] = [
  { token: "bg", varName: "--bg", note: "App ground" },
  { token: "bg-deep", varName: "--bg-deep", note: "Deep wash" },
  { token: "ink", varName: "--ink", note: "Primary text" },
  { token: "muted", varName: "--muted", note: "Secondary text" },
  { token: "panel", varName: "--panel", note: "Panel fill" },
  { token: "panel-raised", varName: "--panel-raised", note: "Raised strip" },
  { token: "line", varName: "--line", note: "Border" },
  { token: "line-strong", varName: "--line-strong", note: "Strong rule" },
  { token: "accent", varName: "--accent", note: "CTA / focus" },
  { token: "accent-soft", varName: "--accent-soft", note: "Soft wash" },
  { token: "good", varName: "--good", note: "Met / beat / +" },
  { token: "warn", varName: "--warn", note: "Caution / sample" },
  { token: "bad", varName: "--bad", note: "Miss / −" },
  { token: "good-soft", varName: "--good-soft", note: "Good wash" },
  { token: "warn-soft", varName: "--warn-soft", note: "Warn wash" },
  { token: "bad-soft", varName: "--bad-soft", note: "Bad wash" },
];

const SPACES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] as const;

const TOC = [
  { id: "principles", label: "Principles" },
  { id: "color", label: "Color" },
  { id: "type", label: "Typography" },
  { id: "space", label: "Space & elevation" },
  { id: "buttons", label: "Buttons" },
  { id: "scores", label: "Scores & badges" },
  { id: "tables", label: "Tables & panels" },
  { id: "feedback", label: "Feedback" },
  { id: "anatomy", label: "Page anatomy" },
  { id: "dont", label: "Do / Don’t" },
] as const;

/**
 * Living CiteAlpha design-system reference (noindex).
 * Spec: docs/DESIGN_SYSTEM.md — extend tokens here; do not invent parallel chrome.
 */
export default function DesignSystemPage() {
  const [toast, setToast] = useState<string | null>(null);
  const [chip, setChip] = useState("sensex");

  return (
    <section className="page design-system-page" data-testid="design-system-page">
      <p className="page-kicker">{LEGAL_ENTITY}</p>
      <h1>{PRODUCT_NAME} design system</h1>
      <p className="muted lede">
        Reference for citealpha.com UI: paper/ink research chrome, evidence-first layout, and the
        components that publish a Guidance Credibility Index. Written spec:{" "}
        <code>docs/DESIGN_SYSTEM.md</code>. This page is not indexed.
      </p>

      <nav className="ds-toc" aria-label="Design system sections">
        {TOC.map((item) => (
          <a key={item.id} href={`#${item.id}`}>
            {item.label}
          </a>
        ))}
      </nav>

      <div className="panel" id="principles">
        <div className="panel-head">
          <h2>Principles</h2>
        </div>
        <ol className="ds-principles">
          <li>
            <strong>One composition</strong> per viewport — one job, not widget soup.
          </li>
          <li>
            <strong>Brand first</strong> — GCI by CiteAlpha is structural, not an eyebrow.
          </li>
          <li>
            <strong>Evidence before chrome</strong> — a dated, dual-cited number beats ten panels.
          </li>
          <li>
            <strong>Honesty</strong> — tier, “Data as of”, and hand-labeled vs sample data travel with
            every score. No synthetic Δ on public surfaces.
          </li>
          <li>
            <strong>Cards last</strong> — panels, rules, and type first; cards only for interaction.
          </li>
        </ol>
      </div>

      <div className="panel" id="color">
        <div className="panel-head">
          <h2>Color</h2>
          <span className="muted">CSS variables on :root</span>
        </div>
        <div className="ds-swatch-grid">
          {COLOR_SWATCHES.map((s) => (
            <div key={s.token} className="ds-swatch">
              <div className="ds-swatch-chip" style={{ background: `var(${s.varName})` }} />
              <div className="ds-swatch-meta">
                <code>{s.varName}</code>
                <span className="muted">{s.note}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="panel" id="type">
        <div className="panel-head">
          <h2>Typography</h2>
        </div>
        <div className="ds-type-stack">
          <p className="page-kicker">Page kicker · IBM Plex Sans</p>
          <h1 className="ds-type-sample">Display title · Source Serif 4</h1>
          <h2 className="ds-type-sample">Section heading</h2>
          <h3 className="ds-type-sample">Subsection</h3>
          <p className="lede muted">
            Lede for domain experts: plain finance English, max ~62 characters of measure on learn
            pages. Keep your market terminal for prices; use CiteAlpha for guidance delivery.
          </p>
          <p>
            Body at 15px. Inline links use accent + underline in prose.{" "}
            <a href="#scores">Jump to scores</a>.
          </p>
          <p className="ds-mono">
            Mono · filing ids and API paths — <code>/api/v1/companies/{"{id}"}/gci</code>
          </p>
        </div>
      </div>

      <div className="panel" id="space">
        <div className="panel-head">
          <h2>Space & elevation</h2>
        </div>
        <div className="ds-space-row" aria-hidden>
          {SPACES.map((n) => (
            <div key={n} className="ds-space-item">
              <div className="ds-space-bar" style={{ width: `var(--space-${n})` }} />
              <code>--space-{n}</code>
            </div>
          ))}
        </div>
        <div className="ds-elevation-row">
          <div className="ds-elev ds-elev-soft">
            <strong>Panel</strong>
            <span className="muted">--shadow-soft</span>
          </div>
          <div className="ds-elev ds-elev-float">
            <strong>Float</strong>
            <span className="muted">--shadow-float</span>
          </div>
          <div className="ds-elev ds-elev-radius">
            <strong>Radius</strong>
            <span className="muted">sm 6 · base 10 · lg 14</span>
          </div>
        </div>
      </div>

      <div className="panel" id="buttons">
        <div className="panel-head">
          <h2>Buttons & chips</h2>
          <span className="muted">One primary action per panel</span>
        </div>
        <div className="ds-row">
          <button type="button" className="btn">
            Primary
          </button>
          <button type="button" className="btn ghost">
            Ghost
          </button>
          <button type="button" className="btn small">
            Small
          </button>
          <button type="button" className="btn ghost small">
            Small ghost
          </button>
          <button type="button" className="btn" disabled>
            Disabled
          </button>
          <Link to="/methodology" className="inline-link">
            Text link
          </Link>
        </div>
        <div className="chip-row" style={{ marginTop: "var(--space-4)" }}>
          {(["sensex", "nifty", "all"] as const).map((id) => (
            <button
              key={id}
              type="button"
              className={`chip${chip === id ? " active" : ""}`}
              onClick={() => setChip(id)}
            >
              {id === "sensex" ? "Sensex" : id === "nifty" ? "Nifty 50" : "All covered"}
            </button>
          ))}
        </div>
      </div>

      <div className="panel" id="scores">
        <div className="panel-head">
          <h2>Scores, tiers & honesty badges</h2>
        </div>
        <div className="ds-score-hero">
          <div>
            <span className="field-label">Guidance Credibility Index</span>
            <ScoreReveal score={78.4} testId="ds-gci-score" />
            <div className="dossier-meta">
              <TierBadge tier="established" />
              <QualityBadge quality="hand_labeled" />
              <span>Data as of 15 Mar 2026</span>
            </div>
            <p className="dossier-record">
              Met or beat revenue guidance in 5 of 6 closed years; missed FY24.
            </p>
          </div>
          <div className="ds-badge-col">
            <div className="ds-badge-row">
              <TierBadge tier="provisional" />
              <TierBadge tier="established" />
              <TierBadge tier="deep" />
              <TierBadge unscored />
            </div>
            <div className="ds-badge-row">
              <QualityBadge quality="hand_labeled" />
              <QualityBadge quality="demo_structured" />
              <QualityBadge quality="market_scaffold" />
            </div>
            <div className="ds-badge-row">
              <span className="score good">78.4</span>
              <span className="score warn">54.0</span>
              <span className="score bad">31.2</span>
            </div>
            <div>
              <p className="muted" style={{ marginBottom: 6 }}>
                Δ only when the series is citeable; otherwise em dash.
              </p>
              <ChangeTriple yoy={1.2} qoq={-0.4} mom={0.3} />
              <div style={{ marginTop: 8 }}>
                <ChangeChip value={null} />
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="panel" id="tables">
        <div className="panel-head">
          <h2>Tables & panels</h2>
        </div>
        <div className="table-scroll">
          <table className="table">
            <thead>
              <tr>
                <th>Company</th>
                <th>Sector</th>
                <th className="num">GCI</th>
                <th>Tier</th>
                <th>Record</th>
              </tr>
            </thead>
            <tbody>
              <tr className="row-link">
                <td>Infosys</td>
                <td>IT services</td>
                <td className="num score good">78.4</td>
                <td>
                  <TierBadge tier="established" />
                </td>
                <td>
                  <span className="chip">5 met</span> <span className="chip">1 missed</span>
                </td>
              </tr>
              <tr className="row-link">
                <td>HDFC Bank</td>
                <td>Banks</td>
                <td className="num score good">72.1</td>
                <td>
                  <TierBadge tier="deep" />
                </td>
                <td>
                  <span className="chip">4 met</span> <span className="chip">2 exceeded</span>
                </td>
              </tr>
              <tr className="row-muted">
                <td>Example Co</td>
                <td>—</td>
                <td className="num">—</td>
                <td>
                  <TierBadge unscored />
                </td>
                <td className="muted">Not yet scored — no analyst-reviewed guidance</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p className="muted" style={{ marginTop: "var(--space-3)", marginBottom: 0 }}>
          Unscored rows sort last in both directions. Public screener never ranks below the confidence
          threshold.
        </p>
      </div>

      <div className="panel" id="feedback">
        <div className="panel-head">
          <h2>Feedback</h2>
        </div>
        <div className="ds-row">
          <button type="button" className="btn small" onClick={() => setToast("Review saved.")}>
            Show toast
          </button>
          <span className="muted">Prefer Toast over muted status for write actions.</span>
        </div>
        <div className="skeleton-row" style={{ marginTop: "var(--space-4)" }} aria-hidden>
          <div className="skeleton-block" style={{ height: 14, width: "40%" }} />
          <div className="skeleton-block" style={{ height: 14, width: "70%" }} />
          <div className="skeleton-block" style={{ height: 14, width: "55%" }} />
        </div>
        <Toast message={toast} tone="good" onDismiss={() => setToast(null)} />
      </div>

      <div className="panel" id="anatomy">
        <div className="panel-head">
          <h2>Public page anatomy</h2>
        </div>
        <div className="ds-anatomy-grid">
          <div>
            <h3>GCI Screener</h3>
            <p className="muted">
              Universe table first · GCI · tier · closed results · record chips · alerts rail. Δ only
              when citeable.
            </p>
            <Link to="/tracker" className="inline-link">
              Open Screener
            </Link>
          </div>
          <div>
            <h3>Company dossier</h3>
            <p className="muted">
              Header → delivery record → evidence (both sources) → revision trail → how calculated →
              methodology links. ≤ 6 guest panels.
            </p>
            <Link to="/methodology" className="inline-link">
              Methodology
            </Link>
          </div>
          <div>
            <h3>Public Snapshot</h3>
            <p className="muted">
              Delivery-record table until enough established names; no synthetic Top/Lowest board.
            </p>
            <Link to="/rankings" className="inline-link">
              Open Snapshot
            </Link>
          </div>
          <div>
            <h3>Landing</h3>
            <p className="muted">
              Brand-first hero · one headline · one support · one CTA group · worked example — not a
              dashboard of stats in the first viewport.
            </p>
            <Link to="/" className="inline-link">
              Open home
            </Link>
          </div>
        </div>
      </div>

      <div className="panel" id="dont">
        <div className="panel-head">
          <h2>Do / Don’t</h2>
        </div>
        <div className="ds-do-grid">
          <ul className="ds-do">
            <li>Extend :root tokens and existing components</li>
            <li>Ship level + tier + as-of with every score</li>
            <li>Use Source Serif + IBM Plex only</li>
            <li>Put fetches in lib/api.ts</li>
            <li>Preserve E2E testids</li>
          </ul>
          <ul className="ds-dont">
            <li>Purple SaaS, cream brochure, or glow chrome</li>
            <li>Buy / Hold / Sell or advice language</li>
            <li>Synthetic Δ, demo tape, or fake peer ranks on public pages</li>
            <li>Raw metric ids in guest UI</li>
            <li>New logo / favicon without an explicit branding ask</li>
          </ul>
        </div>
      </div>
    </section>
  );
}
