import { Link } from "react-router-dom";
import { useI18n } from "../../i18n";
import {
  FINOPS_PRODUCT_NAME,
  finopsCopyrightLine,
  finopsTo,
  isFinopsHost,
} from "../../lib/finops";
import { LEGAL_ENTITY } from "../../lib/legal";

const CONTROLS = [
  "finops.trust.consent",
  "finops.trust.encryption",
  "finops.trust.audit",
  "finops.trust.maker",
  "finops.trust.kill",
  "finops.trust.monitor",
  "finops.trust.residency",
] as const;

export default function FinOpsTrustPage() {
  const { t } = useI18n();
  const onHost = isFinopsHost();

  return (
    <section className="finops-page landing-page" data-testid="finops-trust">
      <div className="panel">
        <p className="landing-kicker">{t("finops.kicker", { entity: LEGAL_ENTITY })}</p>
        <h1>{t("finops.trust.title")}</h1>
        <p className="muted landing-lede">{t("finops.trust.lede", { product: FINOPS_PRODUCT_NAME })}</p>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.trust.controlsTitle")}</h2>
        <ul className="finops-list">
          {CONTROLS.map((key) => (
            <li key={key}>{t(key)}</li>
          ))}
        </ul>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.trust.writeTitle")}</h2>
        <p>{t("finops.trust.writeBody")}</p>
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.trust.outTitle")}</h2>
        <ul className="finops-list">
          <li>{t("finops.trust.out1")}</li>
          <li>{t("finops.trust.out2")}</li>
          <li>{t("finops.trust.out3")}</li>
          <li>{t("finops.trust.out4")}</li>
        </ul>
      </div>

      <p className="landing-cta">
        <Link to={finopsTo("/pilot", onHost)} className="btn primary">
          {t("finops.cta.pilot")}
        </Link>
        <a href="https://citealpha.com/trust" rel="noopener noreferrer" className="landing-text-link">
          {t("finops.trust.gciTrust")}
        </a>
      </p>
      <p className="muted landing-copy">{finopsCopyrightLine()}</p>
    </section>
  );
}
