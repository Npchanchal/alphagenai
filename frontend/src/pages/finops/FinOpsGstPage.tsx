import { FormEvent, useEffect, useState } from "react";
import { useI18n } from "../../i18n";
import { fetchFinOpsGst, postFinOpsGstPack, postFinOpsGstResolve } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import FinOpsGate from "./FinOpsGate";

export default function FinOpsGstPage() {
  return (
    <FinOpsGate>
      <Inner />
    </FinOpsGate>
  );
}

function Inner() {
  const { t } = useI18n();
  const { token } = useAuth();
  const [mismatches, setMismatches] = useState<Record<string, unknown>[]>([]);
  const [packs, setPacks] = useState<Record<string, unknown>[]>([]);
  const [period, setPeriod] = useState("2026-11");
  const [error, setError] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  async function load() {
    const res = await fetchFinOpsGst(token);
    setMismatches(res.mismatches);
    setPacks(res.filing_packs);
  }

  useEffect(() => {
    void load().catch((e) => setError(e instanceof Error ? e.message : "Error"));
  }, [token]);

  async function resolve(id: string) {
    setError(null);
    try {
      await postFinOpsGstResolve(id, "Resolved in FinOps desk", token);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    }
  }

  async function createPack(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setMsg(null);
    try {
      const res = await postFinOpsGstPack(period, token);
      setMsg(String(res.pack.note || t("finops.app.gstPackQueued")));
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  return (
    <section className="finops-page finops-app" data-testid="finops-gst">
      <div className="panel">
        <h1>{t("finops.app.gstTitle")}</h1>
        <p className="muted">{t("finops.app.gstLede")}</p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {msg && <p className="muted">{msg}</p>}
        <h2>{t("finops.app.mismatches")}</h2>
        <ul className="finops-list">
          {mismatches.map((m) => (
            <li key={String(m.id)}>
              {String(m.period)} · {String(m.party)} · {String(m.reason)} · {String(m.status)}
              {m.status === "open" && (
                <>
                  {" "}
                  <button type="button" className="btn-ghost" onClick={() => void resolve(String(m.id))}>
                    {t("finops.app.resolve")}
                  </button>
                </>
              )}
            </li>
          ))}
        </ul>
        <h2>{t("finops.app.filingPacks")}</h2>
        <form className="finops-form" onSubmit={createPack}>
          <label>
            {t("finops.app.period")}
            <input value={period} onChange={(e) => setPeriod(e.target.value)} />
          </label>
          <button type="submit" className="btn primary">
            {t("finops.app.createGstPack")}
          </button>
        </form>
        <ul className="finops-list">
          {packs.map((p) => (
            <li key={String(p.id)}>
              {String(p.period)} · {String(p.status)}
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
