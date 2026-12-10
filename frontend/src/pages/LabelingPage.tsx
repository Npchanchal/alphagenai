import { useEffect } from "react";
import { Link, Navigate, useNavigate, useSearchParams } from "react-router-dom";
import LabelingBoard from "../components/LabelingBoard";
import PlanAccessGate from "../components/PlanAccessGate";
import PlanScopeNotice from "../components/PlanScopeNotice";
import { useAuth } from "../lib/auth";
import { canSeeMethodsCompare } from "../lib/platformRole";
import { useI18n } from "../i18n";

/** Stage 1 — pipeline board only. Company work lives at /labeling/:companyId. */
export default function LabelingPage() {
  const { t } = useI18n();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const legacyCompany = (searchParams.get("company") || "").trim();
  const showMethods = canSeeMethodsCompare(user);

  useEffect(() => {
    document.title = `${t("ui.LabelingPage.title")} · CiteAlpha`;
  }, [t]);

  if (legacyCompany) {
    return <Navigate to={`/labeling/${encodeURIComponent(legacyCompany)}`} replace />;
  }

  return (
    <PlanAccessGate
      feature="labeling"
      title={t("ui.LabelingPage.title")}
      kicker={t("ui.LabelingPage.kicker")}
      description={t("ui.LabelingPage.gate")}
      returnTo="/labeling"
      alternate={{ to: "/tracker", label: t("nav.tracker") }}
      testId="labeling-access-gate"
    >
      <section className="labeling-page labeling-page--wide" data-testid="labeling-page">
        <p className="page-kicker">{t("ui.LabelingPage.kicker")}</p>
        <h1>{t("ui.LabelingPage.title")}</h1>
        <p className="muted lede" style={{ maxWidth: "62ch" }}>
          {t("ui.LabelingPage.boardLede")}
        </p>
        <p className="muted" data-testid="labeling-methods-link">
          {showMethods ? (
            <>
              <Link to="/methods">{t("methods.surfaceLink")}</Link>
              {" · "}
            </>
          ) : null}
          <Link to="/org/gril" data-testid="labeling-gril-link">
            Organisation GRIL
          </Link>
        </p>
        <PlanScopeNotice subject={t("ui.LabelingPage.scopeIndia")} />

        <LabelingBoard
          selectedCompanyId=""
          onSelectCompany={(id) => navigate(`/labeling/${encodeURIComponent(id)}`)}
        />
      </section>
    </PlanAccessGate>
  );
}

