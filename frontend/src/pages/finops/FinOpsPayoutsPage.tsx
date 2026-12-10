import { FormEvent, useEffect, useState } from "react";
import { useI18n } from "../../i18n";
import { fetchFinOpsPayouts, postFinOpsPayout } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import FinOpsGate from "./FinOpsGate";

export default function FinOpsPayoutsPage() {
  return (
    <FinOpsGate>
      <Inner />
    </FinOpsGate>
  );
}

function Inner() {
  const { t } = useI18n();
  const { token } = useAuth();
  const [beneficiary, setBeneficiary] = useState("");
  const [amount, setAmount] = useState("1000");
  const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  async function load() {
    const res = await fetchFinOpsPayouts(token);
    setRows(res.payouts);
  }

  useEffect(() => {
    void load().catch((e) => setError(e instanceof Error ? e.message : "Error"));
  }, [token]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setMsg(null);
    try {
      const res = await postFinOpsPayout(
        {
          beneficiary,
          amount: Number(amount),
          require_checker: true,
        },
        token,
      );
      setMsg(t("finops.app.payoutQueued", { id: String(res.approval.id) }));
      setBeneficiary("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  return (
    <section className="finops-page finops-app" data-testid="finops-payouts">
      <div className="panel">
        <h1>{t("finops.app.payoutsTitle")}</h1>
        <p className="muted">{t("finops.app.payoutsLede")}</p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {msg && <p className="muted">{msg}</p>}
        <form className="finops-form" onSubmit={onSubmit}>
          <label>
            {t("finops.app.beneficiary")}
            <input value={beneficiary} onChange={(e) => setBeneficiary(e.target.value)} required />
          </label>
          <label>
            {t("finops.app.amount")}
            <input value={amount} onChange={(e) => setAmount(e.target.value)} type="number" min="1" step="1" required />
          </label>
          <button type="submit" className="btn primary">
            {t("finops.app.createPayout")}
          </button>
        </form>
        <table className="finops-table">
          <thead>
            <tr>
              <th>{t("finops.app.beneficiary")}</th>
              <th>{t("finops.app.amount")}</th>
              <th>{t("finops.app.status")}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={String(r.id)}>
                <td>{String(r.beneficiary)}</td>
                <td>{String(r.amount)}</td>
                <td>{String(r.status)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
