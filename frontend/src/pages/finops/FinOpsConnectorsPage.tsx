import { FormEvent, useEffect, useState } from "react";
import { useI18n } from "../../i18n";
import {
  fetchFinOpsCash,
  fetchFinOpsWorkspace,
  postFinOpsAcceptMatch,
  postFinOpsBankStatement,
  postFinOpsConnector,
  type FinOpsCashCentre,
} from "../../lib/api";
import { useAuth } from "../../lib/auth";
import FinOpsGate from "./FinOpsGate";

export default function FinOpsConnectorsPage() {
  return (
    <FinOpsGate>
      <Inner />
    </FinOpsGate>
  );
}

function Inner() {
  const { t } = useI18n();
  const { token } = useAuth();
  const [cash, setCash] = useState<FinOpsCashCentre | null>(null);
  const [lines, setLines] = useState<Record<string, unknown>[]>([]);
  const [company, setCompany] = useState("");
  const [bankId, setBankId] = useState("bank_hdfc");
  const [msg, setMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    const [c, ws] = await Promise.all([fetchFinOpsCash(token), fetchFinOpsWorkspace(token)]);
    setCash(c);
    setLines((ws.bank_lines as Record<string, unknown>[]) || []);
  }

  useEffect(() => {
    void refresh().catch((e) => setError(e instanceof Error ? e.message : "Error"));
  }, [token]);

  async function connect(connector: "tally" | "zoho", e: FormEvent) {
    e.preventDefault();
    setError(null);
    setMsg(null);
    try {
      const res = await postFinOpsConnector(connector, { company_name: company || "Connected company" }, token);
      setMsg(t("finops.app.connected", { name: res.company_name || company, connector }));
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  async function uploadStatement(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const res = await postFinOpsBankStatement(
        {
          bank_id: bankId,
          lines: [
            {
              date: new Date().toISOString().slice(0, 10),
              amount: 125000,
              narration: "NEFT SAMPLE RECEIPT",
            },
          ],
        },
        token,
      );
      setMsg(t("finops.app.statementAdded", { n: res.added }));
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  async function accept(lineId: string) {
    setError(null);
    try {
      await postFinOpsAcceptMatch(lineId, token);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  return (
    <section className="finops-page finops-app" data-testid="finops-connectors">
      <div className="panel">
        <h1>{t("finops.app.connectorsTitle")}</h1>
        <p className="muted">{t("finops.app.connectorsLede")}</p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {msg && <p className="muted">{msg}</p>}
        {cash && (
          <ul className="finops-list">
            {Object.entries(cash.connectors).map(([id, c]) => (
              <li key={id}>
                <strong>{id}</strong>: {c.status}
                {c.company_name ? ` · ${c.company_name}` : ""}
                {c.last_sync_at ? ` · ${c.last_sync_at}` : ""}
              </li>
            ))}
          </ul>
        )}
        <form className="finops-form" onSubmit={(e) => connect("tally", e)}>
          <label>
            {t("finops.app.companyName")}
            <input value={company} onChange={(e) => setCompany(e.target.value)} placeholder="Sample Traders Pvt Ltd" />
          </label>
          <div className="landing-cta">
            <button type="submit" className="btn primary">
              {t("finops.app.connectTally")}
            </button>
            <button type="button" className="btn" onClick={(e) => void connect("zoho", e as unknown as FormEvent)}>
              {t("finops.app.connectZoho")}
            </button>
          </div>
        </form>
        <h2>{t("finops.app.bankUpload")}</h2>
        <form className="finops-form" onSubmit={uploadStatement}>
          <label>
            {t("finops.app.bankId")}
            <input value={bankId} onChange={(e) => setBankId(e.target.value)} />
          </label>
          <button type="submit" className="btn">
            {t("finops.app.uploadSampleLine")}
          </button>
        </form>
        <h2>{t("finops.app.matches")}</h2>
        <ul className="finops-list">
          {lines
            .filter((L) => L.match_status === "suggested" || L.match_status === "unmatched")
            .map((L) => (
              <li key={String(L.id)}>
                {String(L.date)} · {String(L.amount)} · {String(L.narration)} · {String(L.match_status)}
                {L.match_status === "suggested" && (
                  <>
                    {" "}
                    <button type="button" className="btn-ghost" onClick={() => void accept(String(L.id))}>
                      {t("finops.app.acceptMatch")}
                    </button>
                  </>
                )}
              </li>
            ))}
        </ul>
      </div>
    </section>
  );
}
