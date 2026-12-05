import { useEffect, useMemo } from "react";
import { Link, useParams } from "react-router-dom";
import LabelWorkbench from "../components/LabelWorkbench";
import LabelingCrumbs from "../components/LabelingCrumbs";
import PlanAccessGate from "../components/PlanAccessGate";
import { useI18n } from "../i18n";

function tickerFromId(id: string): string {
  return id.replace(/^nse_|^bse_/i, "").toUpperCase();
}

/** Stage 2 — AI extract matrix + drafts for one company. */
export default function LabelingCompanyPage() {
  const { t } = useI18n();
  const { companyId: rawId = "" } = useParams();
  const companyId = decodeURIComponent(rawId).trim();
  const ticker = useMemo(() => tickerFromId(companyId), [companyId]);

  useEffect(() => {
    if (!companyId) return;
    document.title = `${ticker} · ${t("ui.LabelingPage.title")} · CiteAlpha`;
  }, [companyId, ticker, t]);

  if (!companyId) {
    return null;
  }

  return (
    <PlanAccessGate
      feature="labeling"
      title={t("ui.LabelingPage.title")}
      kicker={t("ui.LabelingPage.kicker")}
      description={t("ui.LabelingPage.gate")}
      returnTo={`/labeling/${encodeURIComponent(companyId)}`}
      alternate={{ to: "/labeling", label: t("ui.LabelingPage.backBoard") }}
      testId="labeling-access-gate"
    >
      <section className="labeling-page labeling-page--wide" data-testid="labeling-company-page">
        <LabelingCrumbs
          backTo="/labeling"
          backLabel={t("ui.LabelingPage.backBoard")}
          crumbs={[
            { to: "/labeling", label: t("ui.LabelingPage.title") },
            { label: ticker },
            { label: t("ui.LabelingPage.crumbReview") },
          ]}
        />
        <p className="page-kicker">{t("ui.LabelingPage.kicker")}</p>
        <h1>{ticker}</h1>
        <p className="muted lede" style={{ maxWidth: "58ch" }}>
          {t("ui.LabelingPage.companyLede")}
        </p>
        <p className="labeling-page__links muted">
          <Link to={`/companies/${encodeURIComponent(companyId)}`}>
            {t("ui.LabelingPage.openDossier")}
          </Link>
          {" · "}
          <Link to={`/desk?tab=review&company=${encodeURIComponent(companyId)}`}>
            {t("ui.LabelingPage.openReview")}
          </Link>
          {" · "}
          <Link to={`/labeling/${encodeURIComponent(companyId)}/hand`}>
            {t("ui.LabelWorkbench.addHandRow")}
          </Link>
        </p>

        <LabelWorkbench companyId={companyId} mode="review" companyLabel={ticker} />
      </section>
    </PlanAccessGate>
  );
}
