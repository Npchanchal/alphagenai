import { useEffect, useState } from "react";
import { useI18n } from "../../i18n";
import {
  fetchFinOpsApprovals,
  postFinOpsApprovalDecision,
  type FinOpsApproval,
} from "../../lib/api";
import { useAuth } from "../../lib/auth";
import FinOpsGate from "./FinOpsGate";

export default function FinOpsApprovalsPage() {
  return (
    <FinOpsGate>
      <Inner />
    </FinOpsGate>
  );
}

function Inner() {
  const { t } = useI18n();
  const { token } = useAuth();
  const [rows, setRows] = useState<FinOpsApproval[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    const res = await fetchFinOpsApprovals(undefined, token);
    setRows(res.approvals);
  }

  useEffect(() => {
    void load().catch((e) => setError(e instanceof Error ? e.message : "Error"));
  }, [token]);

  async function decide(id: string, decision: "approve" | "reject") {
    setError(null);
    try {
      await postFinOpsApprovalDecision(id, decision, token);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Error");
    }
  }

  return (
    <section className="finops-page finops-app" data-testid="finops-approvals">
      <div className="panel">
        <h1>{t("finops.app.approvalsTitle")}</h1>
        <p className="muted">{t("finops.app.approvalsLede")}</p>
        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}
        <table className="finops-table">
          <thead>
            <tr>
              <th>{t("finops.app.summary")}</th>
              <th>{t("finops.app.kind")}</th>
              <th>{t("finops.app.status")}</th>
              <th>{t("finops.app.actions")}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{r.summary}</td>
                <td>{r.kind}</td>
                <td>{r.status}</td>
                <td>
                  {r.status === "pending" && (
                    <>
                      <button type="button" className="btn-ghost" onClick={() => void decide(r.id, "approve")}>
                        {t("finops.app.approve")}
                      </button>{" "}
                      <button type="button" className="btn-ghost" onClick={() => void decide(r.id, "reject")}>
                        {t("finops.app.reject")}
                      </button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
