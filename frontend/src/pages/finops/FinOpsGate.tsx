import { Link } from "react-router-dom";
import { useI18n } from "../../i18n";
import { useAuth } from "../../lib/auth";
import { useEntitlements } from "../../lib/entitlements";
import { finopsTo, isFinopsHost } from "../../lib/finops";

/** Seat gate for live FinOps surfaces. */
export default function FinOpsGate({ children }: { children: React.ReactNode }) {
  const { t } = useI18n();
  const { user } = useAuth();
  const { has, loading } = useEntitlements();
  const onHost = isFinopsHost();
  const signedIn = Boolean(user && user.kind !== "guest");
  const hasFinops = has("finops");

  if (!signedIn) {
    return (
      <section className="finops-page panel" data-testid="finops-gate">
        <h1>{t("finops.gate.title")}</h1>
        <p className="muted">{t("finops.gate.signIn")}</p>
        <p className="landing-cta">
          <Link to="/login" className="btn primary">
            {t("common.login")}
          </Link>
          <Link to={finopsTo("/pilot", onHost)} className="landing-text-link">
            {t("finops.cta.pilot")}
          </Link>
        </p>
      </section>
    );
  }

  if (loading) {
    return (
      <section className="finops-page panel">
        <p className="muted">{t("common.loading")}</p>
      </section>
    );
  }

  if (!hasFinops) {
    return (
      <section className="finops-page panel" data-testid="finops-gate-plan">
        <h1>{t("finops.gate.title")}</h1>
        <p className="muted">{t("finops.gate.plan")}</p>
        <p className="landing-cta">
          <Link to={finopsTo("/pilot", onHost)} className="btn primary">
            {t("finops.cta.pilot")}
          </Link>
        </p>
      </section>
    );
  }

  return <>{children}</>;
}
