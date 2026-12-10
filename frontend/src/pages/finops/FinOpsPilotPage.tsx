import PilotRequestForm from "../../components/PilotRequestForm";
import { useI18n } from "../../i18n";
import { FINOPS_PRODUCT_NAME, finopsCopyrightLine } from "../../lib/finops";
import { LEGAL_ENTITY } from "../../lib/legal";

export default function FinOpsPilotPage() {
  const { t } = useI18n();

  return (
    <section className="finops-page landing-page pilot-page" data-testid="finops-pilot">
      <div className="panel landing-pilot">
        <p className="landing-kicker">{LEGAL_ENTITY}</p>
        <h1 style={{ marginTop: 0 }}>{t("finops.pilot.title", { product: FINOPS_PRODUCT_NAME })}</h1>
        <p className="muted landing-lede">{t("finops.pilot.lede")}</p>
        <PilotRequestForm source="finops-pilot" />
      </div>
      <p className="muted landing-copy">{finopsCopyrightLine()}</p>
    </section>
  );
}
