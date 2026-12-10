import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useI18n } from "../../i18n";
import {
  fetchFinOpsCash,
  postFinOpsKillSwitch,
  type FinOpsCashCentre,
} from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { finopsTo, isFinopsHost } from "../../lib/finops";
import FinOpsGate from "./FinOpsGate";

function inr(n: number): string {
  return n.toLocaleString("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
}

export default function FinOpsCashPage() {
  return (
    <FinOpsGate>
      <CashInner />
    </FinOpsGate>
  );
}

function CashInner() {
  const { t } = useI18n();
  const { token, user } = useAuth();
  const onHost = isFinopsHost();
  const [cash, setCash] = useState<FinOpsCashCentre | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function load() {
    setError(null);
    try {
      setCash(await fetchFinOpsCash(token));
    } catch (e) {
      setError(e instanceof Error ? e.message : t("finops.app.loadError"));
    }
  }

  useEffect(() => {
    void load();
  }, [token]);

  async function toggleKill(e: FormEvent) {
    e.preventDefault();
    if (!cash) return;
    setBusy(true);
    try {
      await postFinOpsKillSwitch(!cash.kill_switch, token);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : t("finops.app.loadError"));
    } finally {
      setBusy(false);
    }
  }

  const admin = user?.role === "admin" || user?.role === "owner";

  return (
    <section className="finops-page finops-app" data-testid="finops-cash">
      <div className="panel">
        <p className="landing-kicker">{t("finops.app.cashKicker")}</p>
        <h1>{t("finops.app.cashTitle")}</h1>
        <p className="muted">{t("finops.app.cashLede")}</p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {!cash && !error && <p className="muted">{t("common.loading")}</p>}
        {cash && (
          <>
            <p className="muted" data-testid="finops-as-of">
              {t("finops.app.asOf", { date: cash.as_of })}
              {cash.data_quality === "sample_books" ? ` · ${t("finops.app.sample")}` : ""}
              {cash.kill_switch ? ` · ${t("finops.app.killed")}` : ""}
            </p>
            <div className="finops-kpi-grid">
              <div className="finops-kpi">
                <p className="muted">{t("finops.app.kpi.cash")}</p>
                <p className="finops-kpi-value" data-testid="finops-cash-balance">
                  {inr(cash.cash_balance)}
                </p>
              </div>
              <div className="finops-kpi">
                <p className="muted">{t("finops.app.kpi.ar")}</p>
                <p className="finops-kpi-value">{inr(cash.receivables_total)}</p>
              </div>
              <div className="finops-kpi">
                <p className="muted">{t("finops.app.kpi.ap")}</p>
                <p className="finops-kpi-value">{inr(cash.payables_total)}</p>
              </div>
              <div className="finops-kpi">
                <p className="muted">{t("finops.app.kpi.runway")}</p>
                <p className="finops-kpi-value">
                  {cash.runway_days_estimate != null
                    ? t("finops.app.kpi.runwayDays", { n: cash.runway_days_estimate })
                    : "—"}
                </p>
              </div>
            </div>
            {cash.alerts.length > 0 && (
              <ul className="finops-list" data-testid="finops-alerts">
                {cash.alerts.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
            )}
            <h2>{t("finops.app.banks")}</h2>
            <table className="finops-table">
              <thead>
                <tr>
                  <th>{t("finops.app.bankName")}</th>
                  <th>{t("finops.app.balance")}</th>
                  <th>{t("finops.app.asOfCol")}</th>
                </tr>
              </thead>
              <tbody>
                {cash.banks.map((b) => (
                  <tr key={b.id}>
                    <td>{b.name}</td>
                    <td>{inr(b.balance)}</td>
                    <td>{b.as_of}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <h2>{t("finops.app.aging")}</h2>
            <ul className="finops-list">
              {Object.entries(cash.aging).map(([bucket, amt]) => (
                <li key={bucket}>
                  {bucket}: {inr(amt)}
                </li>
              ))}
            </ul>
            <p className="landing-cta">
              <Link to={finopsTo("/connectors", onHost)}>{t("finops.nav.connectors")}</Link>
              {" · "}
              <Link to={finopsTo("/approvals", onHost)}>{t("finops.nav.approvals")}</Link>
              {" · "}
              <Link to={finopsTo("/payouts", onHost)}>{t("finops.nav.payouts")}</Link>
              {" · "}
              <Link to={finopsTo("/gst", onHost)}>{t("finops.nav.gst")}</Link>
              {" · "}
              <Link to={finopsTo("/lender", onHost)}>{t("finops.nav.lender")}</Link>
            </p>
            {admin && (
              <form onSubmit={toggleKill} className="finops-kill">
                <button type="submit" className="btn" disabled={busy} data-testid="finops-kill-switch">
                  {cash.kill_switch ? t("finops.app.killOff") : t("finops.app.killOn")}
                </button>
              </form>
            )}
          </>
        )}
      </div>
    </section>
  );
}
