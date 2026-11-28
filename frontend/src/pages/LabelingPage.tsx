import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import CompanyPicker from "../components/CompanyPicker";
import LabelWorkbench from "../components/LabelWorkbench";
import LabelingBoard from "../components/LabelingBoard";
import LabelingQueuePanel from "../components/LabelingQueuePanel";
import PlanAccessGate from "../components/PlanAccessGate";
import PlanScopeNotice from "../components/PlanScopeNotice";
import {
  fetchCompanies,
  type CompanySummary,
} from "../lib/api";
import { useAuth } from "../lib/auth";
import { useEntitlements } from "../lib/entitlements";
import { useMarketChoice } from "../lib/markets";
import { useI18n } from "../i18n";

/** Dedicated hand-label UI — board first, then workbench. */
export default function LabelingPage() {
  const { t } = useI18n();
  const { preferences } = useAuth();
  const { inPlan } = useEntitlements();
  const { market, markets } = useMarketChoice();
  const [searchParams, setSearchParams] = useSearchParams();
  const [listed, setCompanies] = useState<CompanySummary[]>([]);
  const [companyId, setCompanyId] = useState(() => searchParams.get("company") || "infy");
  const [showWorkbench, setShowWorkbench] = useState(() => Boolean(searchParams.get("company")));

  const companies = useMemo(() => listed.filter(inPlan), [listed, inPlan]);
  const selected = useMemo(
    () => companies.find((c) => c.id === companyId) ?? null,
    [companies, companyId],
  );
  const marketName = markets.find((m) => m.id === market)?.name || market;

  useEffect(() => {
    const index = preferences?.default_index ?? "SENSEX";
    fetchCompanies({ market, index, limit: 200 })
      .then(setCompanies)
      .catch(() => setCompanies([]));
  }, [market, preferences?.default_index]);

  useEffect(() => {
    if (companies[0] && !companies.find((r) => r.id === companyId)) {
      setCompanyId(companies[0].id);
    }
  }, [companies, companyId]);

  useEffect(() => {
    const next = new URLSearchParams(searchParams);
    if (companyId) next.set("company", companyId);
    else next.delete("company");
    if (next.toString() !== searchParams.toString()) {
      setSearchParams(next, { replace: true });
    }
  }, [companyId, searchParams, setSearchParams]);

  function pickCompany(id: string) {
    setCompanyId(id);
    setShowWorkbench(true);
    window.requestAnimationFrame(() => {
      document.getElementById("labeling-workbench")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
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
          {t("ui.LabelingPage.lede")}
        </p>
        <PlanScopeNotice subject={marketName} />

        <div className="labeling-page__stack">
          <LabelingBoard selectedCompanyId={companyId} onSelectCompany={pickCompany} />

          <div id="labeling-workbench" className="labeling-page__work">
            <div className="desk-picker-row labeling-page__picker">
              <CompanyPicker
                companies={companies}
                value={companyId}
                onChange={(id) => {
                  setCompanyId(id);
                  setShowWorkbench(true);
                }}
                label={t("ui.LabelingPage.company")}
                testId="labeling-company-picker"
              />
              {selected ? (
                <span className="muted" style={{ fontSize: 13 }}>
                  <Link to={`/companies/${companyId}`}>{t("ui.LabelingPage.openDossier")}</Link>
                  {" · "}
                  <Link to={`/desk?tab=review&company=${encodeURIComponent(companyId)}`}>
                    {t("ui.LabelingPage.openReview")}
                  </Link>
                  {" · "}
                  <Link to="/desk">{t("nav.desk")}</Link>
                </span>
              ) : null}
              {!showWorkbench ? (
                <button
                  type="button"
                  className="btn-primary"
                  onClick={() => setShowWorkbench(true)}
                >
                  {t("ui.LabelingPage.openWorkbench")}
                </button>
              ) : null}
            </div>

            {showWorkbench ? (
              <>
                <LabelWorkbench companyId={companyId} />
                <LabelingQueuePanel
                  companyId={companyId}
                  companyLabel={selected?.ticker || companyId}
                />
              </>
            ) : (
              <p className="muted labeling-page__hint">{t("ui.LabelingPage.pickHint")}</p>
            )}
          </div>
        </div>
      </section>
    </PlanAccessGate>
  );
}
