import { NavLink } from "react-router-dom";
import { useI18n } from "../i18n";
import { finopsTo, isFinopsHost, type FinOpsShortPath } from "../lib/finops";

const LINKS: { short: FinOpsShortPath; labelKey: string; end?: boolean }[] = [
  { short: "/", labelKey: "finops.nav.home", end: true },
  { short: "/app", labelKey: "finops.nav.cash" },
  { short: "/connectors", labelKey: "finops.nav.connectors" },
  { short: "/approvals", labelKey: "finops.nav.approvals" },
  { short: "/payouts", labelKey: "finops.nav.payouts" },
  { short: "/gst", labelKey: "finops.nav.gst" },
  { short: "/lender", labelKey: "finops.nav.lender" },
  { short: "/modules", labelKey: "finops.nav.modules" },
  { short: "/trust", labelKey: "finops.nav.trust" },
  { short: "/pilot", labelKey: "finops.nav.pilot" },
];

export default function FinOpsNav() {
  const { t } = useI18n();
  const onHost = isFinopsHost();

  return (
    <div className="finops-nav" data-testid="finops-nav">
      {LINKS.map((link) => (
        <NavLink
          key={link.short}
          to={finopsTo(link.short, onHost)}
          end={link.end}
          className={({ isActive }) => (isActive ? "active" : undefined)}
        >
          {t(link.labelKey)}
        </NavLink>
      ))}
      <a className="finops-nav-gci" href="https://citealpha.com/" rel="noopener noreferrer">
        {t("finops.nav.gci")}
      </a>
    </div>
  );
}
