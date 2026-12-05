import { useEffect, useMemo } from "react";
import { useParams } from "react-router-dom";
import LabelWorkbench from "../components/LabelWorkbench";
import LabelingCrumbs from "../components/LabelingCrumbs";
import PlanAccessGate from "../components/PlanAccessGate";
import { useI18n } from "../i18n";

function tickerFromId(id: string): string {
  return id.replace(/^nse_|^bse_/i, "").toUpperCase();
}

/** Stage 3 — hand-labeled outcome form for one company. */
export default function LabelingHandPage() {
  const { t } = useI18n();
  const { companyId: rawId = "" } = useParams();
  const companyId = decodeURIComponent(rawId).trim();
  const ticker = useMemo(() => tickerFromId(companyId), [companyId]);
  const reviewPath = `/labeling/${encodeURIComponent(companyId)}`;

  useEffect(() => {
    if (!companyId) return;
    document.title = `${ticker} · hand label · CiteAlpha`;
  }, [companyId, ticker]);

  if (!companyId) return null;

  return (
    <PlanAccessGate
      feature="labeling"
      title={t("ui.LabelingPage.title")}
      kicker={t("ui.LabelingPage.kicker")}
      description={t("ui.LabelingPage.gate")}
      returnTo={`/labeling/${encodeURIComponent(companyId)}/hand`}
      alternate={{ to: reviewPath, label: t("ui.LabelingPage.backReview") }}
      testId="labeling-access-gate"
    >
      <section className="labeling-page labeling-page--wide" data-testid="labeling-hand-page">
        <LabelingCrumbs
          backTo={reviewPath}
          backLabel={t("ui.LabelingPage.backReview")}
          crumbs={[
            { to: "/labeling", label: t("ui.LabelingPage.title") },
            { to: reviewPath, label: ticker },
            { label: t("ui.LabelingPage.crumbHand") },
          ]}
        />
        <p className="page-kicker">{t("ui.LabelingPage.kicker")}</p>
        <h1>{t("ui.LabelWorkbench.addHandRow")}</h1>
        <p className="muted lede" style={{ maxWidth: "58ch" }}>
          {t("ui.LabelingPage.handLede")}
        </p>

        <LabelWorkbench companyId={companyId} mode="hand" companyLabel={ticker} />
      </section>
    </PlanAccessGate>
  );
}
