import { lazy, Suspense, useEffect, useState } from "react";
import { Route, Routes, useLocation } from "react-router-dom";
import BrandLogo from "../../components/BrandLogo";
import ConsentBanner from "../../components/ConsentBanner";
import FinOpsNav from "../../components/FinOpsNav";
import PageAnalytics from "../../components/PageAnalytics";
import RouteErrorBoundary from "../../components/RouteErrorBoundary";
import RouteFallback from "../../components/RouteFallback";
import SeoHead from "../../components/SeoHead";
import { useI18n } from "../../i18n";
import { FINOPS_PRODUCT_NAME } from "../../lib/finops";

const FinOpsHomePage = lazy(() => import("./FinOpsHomePage"));
const FinOpsModulesPage = lazy(() => import("./FinOpsModulesPage"));
const FinOpsTrustPage = lazy(() => import("./FinOpsTrustPage"));
const FinOpsPilotPage = lazy(() => import("./FinOpsPilotPage"));
const FinOpsCashPage = lazy(() => import("./FinOpsCashPage"));
const FinOpsConnectorsPage = lazy(() => import("./FinOpsConnectorsPage"));
const FinOpsApprovalsPage = lazy(() => import("./FinOpsApprovalsPage"));
const FinOpsPayoutsPage = lazy(() => import("./FinOpsPayoutsPage"));
const FinOpsGstPage = lazy(() => import("./FinOpsGstPage"));
const FinOpsLenderPage = lazy(() => import("./FinOpsLenderPage"));
const LegalPage = lazy(() => import("../LegalPage"));
const NotFoundPage = lazy(() => import("../NotFoundPage"));

/** Product shell for finops.citealpha.com (short paths: /, /modules, /trust, /pilot). */
export default function FinOpsApp() {
  const { t } = useI18n();
  const location = useLocation();
  const [navOpen, setNavOpen] = useState(false);

  useEffect(() => {
    setNavOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    document.documentElement.dataset.product = "finops";
    return () => {
      delete document.documentElement.dataset.product;
    };
  }, []);

  return (
    <div className="app-shell finops-shell" data-testid="finops-shell">
      <SeoHead />
      <PageAnalytics />
      <a href="#main" className="skip-link">
        {t("app.skipToContent")}
      </a>
      <header className="topbar" data-frame="full">
        <div className="brand-block">
          <BrandLogo />
          <span className="finops-brand-mark">{FINOPS_PRODUCT_NAME}</span>
        </div>
        <button
          type="button"
          className="nav-toggle"
          aria-expanded={navOpen}
          aria-controls="finops-primary-nav"
          data-testid="nav-toggle"
          onClick={() => setNavOpen((v) => !v)}
        >
          <span className="nav-toggle-bars" aria-hidden />
          {t("app.menu")}
        </button>
        <nav
          id="finops-primary-nav"
          className={`topnav ${navOpen ? "open" : ""}`}
          aria-label={t("finops.nav.aria")}
        >
          <FinOpsNav />
        </nav>
      </header>
      <ConsentBanner />
      <main id="main" className="app-main">
        <RouteErrorBoundary>
          <Suspense fallback={<RouteFallback />}>
            <Routes>
              <Route path="/" element={<FinOpsHomePage />} />
              <Route path="/modules" element={<FinOpsModulesPage />} />
              <Route path="/trust" element={<FinOpsTrustPage />} />
              <Route path="/pilot" element={<FinOpsPilotPage />} />
              <Route path="/app" element={<FinOpsCashPage />} />
              <Route path="/connectors" element={<FinOpsConnectorsPage />} />
              <Route path="/approvals" element={<FinOpsApprovalsPage />} />
              <Route path="/payouts" element={<FinOpsPayoutsPage />} />
              <Route path="/gst" element={<FinOpsGstPage />} />
              <Route path="/lender" element={<FinOpsLenderPage />} />
              <Route path="/terms" element={<LegalPage />} />
              <Route path="/privacy" element={<LegalPage />} />
              <Route path="/404" element={<NotFoundPage />} />
              <Route path="*" element={<NotFoundPage path={location.pathname} />} />
            </Routes>
          </Suspense>
        </RouteErrorBoundary>
      </main>
      <footer className="site-footer finops-footer">
        <p className="muted">
          {t("finops.footer.line")} ·{" "}
          <a href="https://citealpha.com/" rel="noopener noreferrer">
            CiteAlpha
          </a>
        </p>
      </footer>
    </div>
  );
}
