import Disclaimer from "../components/Disclaimer";
import HubSpotFormEmbed from "../components/HubSpotFormEmbed";
import { useI18n } from "../i18n";
import PilotRequestForm from "../components/PilotRequestForm";
import { HUBSPOT_FORM_RESEARCH_BRIEF } from "../lib/hubspotForms";
import { copyrightLine, LEGAL_ENTITY, PRODUCT_NAME } from "../lib/legal";

/** Dedicated pilot intake page — public, no auth required. */
export default function PilotRequestPage() {
  const { t } = useI18n();
  return (
    <section className="landing-page pilot-page" data-testid="pilot-request-page">
      <div className="panel landing-pilot">
        <p className="landing-kicker">{LEGAL_ENTITY}</p>
        <h1 style={{ marginTop: 0 }}>{t("ui.PilotRequestPage.title", { product: PRODUCT_NAME })}</h1>
        <p className="muted landing-lede">
          {t("ui.PilotRequestPage.lede")}
        </p>
        <PilotRequestForm source="pilot-page" />
      </div>
      <div className="panel" data-testid="pilot-research-brief">
        <h2 style={{ marginTop: 0 }}>{t("ui.HubSpotBrief.title")}</h2>
        <p className="muted">{t("ui.HubSpotBrief.lede")}</p>
        <HubSpotFormEmbed formId={HUBSPOT_FORM_RESEARCH_BRIEF} source="pilot-brief" />
      </div>
      <Disclaimer />
      <p className="muted landing-copy">{copyrightLine()}</p>
    </section>
  );
}
