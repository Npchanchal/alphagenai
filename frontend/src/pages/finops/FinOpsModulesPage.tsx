import { Link } from "react-router-dom";
import { useI18n } from "../../i18n";
import {
  FINOPS_MODULES,
  FINOPS_PRODUCT_NAME,
  finopsCopyrightLine,
  finopsTo,
  isFinopsHost,
} from "../../lib/finops";

const AI = [
  "finops.ai.ocr",
  "finops.ai.entity",
  "finops.ai.match",
  "finops.ai.forecast",
  "finops.ai.risk",
  "finops.ai.recommend",
  "finops.ai.hitl",
  "finops.ai.audit",
] as const;

export default function FinOpsModulesPage() {
  const { t } = useI18n();
  const onHost = isFinopsHost();

  return (
    <section className="finops-page landing-page" data-testid="finops-modules">
      <div className="panel">
        <p className="landing-kicker">{FINOPS_PRODUCT_NAME}</p>
        <h1>{t("finops.modules.title")}</h1>
        <p className="muted landing-lede">{t("finops.modules.lede")}</p>
      </div>

      <div className="finops-module-grid finops-module-grid-full">
        {FINOPS_MODULES.map((m) => (
          <div key={m.id} className="finops-module-tile panel" data-testid={`finops-mod-${m.id}`}>
            <h2>{t(m.titleKey)}</h2>
            <p className="muted">{t(m.textKey)}</p>
          </div>
        ))}
      </div>

      <div className="finops-section panel">
        <h2>{t("finops.modules.aiTitle")}</h2>
        <p className="muted">{t("finops.modules.aiLede")}</p>
        <ul className="finops-list">
          {AI.map((key) => (
            <li key={key}>{t(key)}</li>
          ))}
        </ul>
        <p className="muted">{t("finops.modules.aiRule")}</p>
      </div>

      <p className="landing-cta">
        <Link to={finopsTo("/pilot", onHost)} className="btn primary">
          {t("finops.cta.pilot")}
        </Link>
        <Link to={finopsTo("/", onHost)} className="landing-text-link">
          {t("finops.cta.home")}
        </Link>
      </p>
      <p className="muted landing-copy">{finopsCopyrightLine()}</p>
    </section>
  );
}
