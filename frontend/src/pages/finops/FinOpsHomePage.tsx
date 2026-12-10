import { Link } from "react-router-dom";
import PilotRequestForm from "../../components/PilotRequestForm";
import { useI18n } from "../../i18n";
import {
  FINOPS_MODULES,
  FINOPS_PRODUCT_NAME,
  FINOPS_TAGLINE,
  finopsCopyrightLine,
  finopsTo,
  isFinopsHost,
} from "../../lib/finops";
import { LEGAL_ENTITY } from "../../lib/legal";
import { trackEvent } from "../../lib/analytics";

const JOURNEYS = [
  "finops.journey.onboard",
  "finops.journey.invoice",
  "finops.journey.collect",
  "finops.journey.pay",
  "finops.journey.gst",
  "finops.journey.lender",
] as const;

const EXTERNAL = [
  "finops.ext.erp",
  "finops.ext.bank",
  "finops.ext.gst",
  "finops.ext.comms",
  "finops.ext.lender",
] as const;

export default function FinOpsHomePage() {
  const { t } = useI18n();
  const onHost = isFinopsHost();

  return (
    <section className="finops-page landing-page" data-testid="finops-home">
      <div className="finops-hero panel">
        <p className="landing-kicker">{t("finops.kicker", { entity: LEGAL_ENTITY })}</p>
        <h1>{FINOPS_PRODUCT_NAME}</h1>
        <p className="landing-tagline">{FINOPS_TAGLINE}</p>
        <p className="muted landing-lede">{t("finops.home.lede")}</p>
        <div className="landing-cta">
          <Link
            to={finopsTo("/app", onHost)}
            className="btn primary"
            data-testid="finops-cta-cash"
          >
            {t("finops.nav.cash")}
          </Link>
          <Link
            to={finopsTo("/pilot", onHost)}
            className="landing-text-link"
            data-testid="finops-cta-pilot"
            onClick={() => trackEvent("pilot_cta", { source: "finops-home", type: "link" })}
          >
            {t("finops.cta.pilot")}
          </Link>
          <Link to={finopsTo("/modules", onHost)} className="landing-text-link" data-testid="finops-cta-modules">
            {t("finops.cta.modules")}
          </Link>
        </div>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.home.promiseTitle")}</h2>
        <p className="muted">{t("finops.home.promiseLede")}</p>
        <ul className="finops-list">
          <li>{t("finops.home.promise1")}</li>
          <li>{t("finops.home.promise2")}</li>
          <li>{t("finops.home.promise3")}</li>
          <li>{t("finops.home.promise4")}</li>
        </ul>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.home.modulesTitle")}</h2>
        <p className="muted">{t("finops.home.modulesLede")}</p>
        <div className="finops-module-grid">
          {FINOPS_MODULES.slice(0, 4).map((m) => (
            <div key={m.id} className="finops-module-tile">
              <h3>{t(m.titleKey)}</h3>
              <p className="muted">{t(m.textKey)}</p>
            </div>
          ))}
        </div>
        <p>
          <Link to={finopsTo("/modules", onHost)}>{t("finops.cta.allModules")}</Link>
        </p>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.home.connectTitle")}</h2>
        <p className="muted">{t("finops.home.connectLede")}</p>
        <ul className="finops-list">
          {EXTERNAL.map((key) => (
            <li key={key}>{t(key)}</li>
          ))}
        </ul>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.home.journeyTitle")}</h2>
        <ol className="finops-list">
          {JOURNEYS.map((key) => (
            <li key={key}>{t(key)}</li>
          ))}
        </ol>
      </div>

      <div className="finops-section panel" id="pilot-request">
        <h2>{t("finops.home.pilotTitle")}</h2>
        <p className="muted">{t("finops.home.pilotLede")}</p>
        <PilotRequestForm source="finops-home" />
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.home.sisterTitle")}</h2>
        <p className="muted">{t("finops.home.sisterLede")}</p>
        <p>
          <a href="https://citealpha.com/" rel="noopener noreferrer">
            {t("finops.home.sisterLink")}
          </a>
          {" · "}
          <Link to={finopsTo("/trust", onHost)}>{t("finops.nav.trust")}</Link>
        </p>
      </div>

      <p className="muted landing-copy">{finopsCopyrightLine()}</p>
    </section>
  );
}
