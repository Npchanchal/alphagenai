import { FormEvent, useEffect, useState } from "react";
import { useI18n } from "../../i18n";
import {
  fetchFinOpsLender,
  fetchFinOpsLenderPortal,
  postFinOpsLenderConsent,
  postFinOpsLenderPack,
} from "../../lib/api";
import { useAuth } from "../../lib/auth";
import FinOpsGate from "./FinOpsGate";

export default function FinOpsLenderPage() {
  return (
    <FinOpsGate>
      <Inner />
    </FinOpsGate>
  );
}

function Inner() {
  const { t } = useI18n();
  const { token } = useAuth();
  const [name, setName] = useState("");
  const [consents, setConsents] = useState<Record<string, unknown>[]>([]);
  const [packs, setPacks] = useState<Record<string, unknown>[]>([]);
  const [portalToken, setPortalToken] = useState<string | null>(null);
  const [preview, setPreview] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  async function load() {
    const res = await fetchFinOpsLender(token);
    setConsents(res.consents);
    setPacks(res.packs);
  }

  useEffect(() => {
    void load().catch((e) => setError(e instanceof Error ? e.message : "Error"));
  }, [token]);

  async function grant(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setMsg(null);
    try {
      const res = await postFinOpsLenderConsent({ lender_name: name, scope: ["cash", "aging", "gst"], days: 30 }, token);
      setPortalToken(res.token);
      setMsg(t("finops.app.consentGranted"));
      setName("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  async function requestShare(consentId: string) {
    setError(null);
    try {
      await postFinOpsLenderPack(consentId, token);
      setMsg(t("finops.app.lenderPackQueued"));
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  async function previewPortal() {
    if (!portalToken) return;
    setError(null);
    try {
      setPreview(await fetchFinOpsLenderPortal(portalToken));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error");
    }
  }

  return (
    <section className="finops-page finops-app" data-testid="finops-lender">
      <div className="panel">
        <h1>{t("finops.app.lenderTitle")}</h1>
        <p className="muted">{t("finops.app.lenderLede")}</p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        {msg && <p className="muted">{msg}</p>}
        <form className="finops-form" onSubmit={grant}>
          <label>
            {t("finops.app.lenderName")}
            <input value={name} onChange={(e) => setName(e.target.value)} required />
          </label>
          <button type="submit" className="btn primary">
            {t("finops.app.grantConsent")}
          </button>
        </form>
        {portalToken && (
          <p className="muted">
            {t("finops.app.portalTokenHint")}{" "}
            <button type="button" className="btn-ghost" onClick={() => void previewPortal()}>
              {t("finops.app.previewPortal")}
            </button>
          </p>
        )}
        {preview && (
          <pre className="finops-pre" data-testid="finops-lender-preview">
            {JSON.stringify(preview, null, 2)}
          </pre>
        )}
        <h2>{t("finops.app.consents")}</h2>
        <ul className="finops-list">
          {consents.map((c) => (
            <li key={String(c.id)}>
              {String(c.lender_name)} · {String(c.status)} · {(c.scope as string[])?.join(", ")}
              {" "}
              <button type="button" className="btn-ghost" onClick={() => void requestShare(String(c.id))}>
                {t("finops.app.requestShare")}
              </button>
            </li>
          ))}
        </ul>
        <h2>{t("finops.app.lenderPacks")}</h2>
        <ul className="finops-list">
          {packs.map((p) => (
            <li key={String(p.id)}>
              {String(p.lender_name)} · {String(p.status)}
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}
