import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import Skeleton from "../components/Skeleton";
import {
  fetchAdminPortalMe,
  fetchAdminPortalSystem,
  fetchLabelingQueue,
  fetchMetaFlags,
  fetchMetrics,
  fetchTaxonomyStatus,
  postTaxonomyFormulaSignoff,
  runAdminGrilJob,
  type AdminGrilJob,
  type LabelingQueueItem,
  type MetricCatalogRow,
} from "../lib/api";
import { useAuth } from "../lib/auth";
import { useEntitlements } from "../lib/entitlements";
import { metricDisplayName } from "../lib/score";

type TaxonomyStatus = {
  taxonomy_version?: string;
  metric_count?: number;
  formalisation_complete?: number;
  formalisation_incomplete?: number;
  unsigned_formula_links?: number;
  retirement_candidates?: number;
  formula_signoff_count?: number;
  retro_identify_count?: number;
  last_review?: { at?: string; by?: string; note?: string } | null;
  publish_path?: {
    ok?: boolean;
    gril_extended_on_publish_path?: boolean;
    qual_composite_publish_approved?: boolean;
    published_algorithm_id?: string;
    note?: string;
  };
};

const GRIL_QUEUE_KINDS = new Set(["taxonomy_discovery", "conditional_pending"]);

/**
 * Organisation home for GRIL: taxonomy, formalisation, discovery queue, and ops runners.
 * Does not change published GCI levels.
 */
export default function OrgGrilPage() {
  const { user, token, loading: authLoading } = useAuth();
  const { has, loading: entitlementsLoading } = useEntitlements();
  const [status, setStatus] = useState<TaxonomyStatus | null>(null);
  const [queue, setQueue] = useState<LabelingQueueItem[]>([]);
  const [metrics, setMetrics] = useState<MetricCatalogRow[]>([]);
  const [flags, setFlags] = useState<Record<string, boolean | string>>({});
  const [jobs, setJobs] = useState<AdminGrilJob[]>([]);
  const [canRunOps, setCanRunOps] = useState(false);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [running, setRunning] = useState<string | null>(null);
  const [result, setResult] = useState<Record<string, unknown> | null>(null);
  const [signing, setSigning] = useState<string | null>(null);

  const canLabel = has("labeling") || has("gril_extended");
  const orgOk =
    !!user && user.kind !== "guest" && user.account_type !== "retail" && !!user.org_id;

  const reload = useCallback(async () => {
    if (!token || !canLabel) return;
    setLoading(true);
    setErr(null);
    try {
      const [tax, q, meta, catalog, portal] = await Promise.all([
        fetchTaxonomyStatus().catch(() => null),
        fetchLabelingQueue().catch(() => ({ items: [] as LabelingQueueItem[] })),
        fetchMetaFlags().catch(() => null),
        fetchMetrics().catch(() => ({ metrics: [] as MetricCatalogRow[] })),
        fetchAdminPortalMe(token).catch(() => null),
      ]);
      setStatus(tax);
      setQueue((q.items || []).filter((i) => GRIL_QUEUE_KINDS.has(String(i.kind || ""))));
      setFlags((meta?.feature_flags || {}) as Record<string, boolean | string>);
      setMetrics(catalog.metrics || []);
      const perms = new Set(portal?.permissions || []);
      const ops = perms.has("system.ops");
      setCanRunOps(ops);
      if (ops) {
        const sys = await fetchAdminPortalSystem(token).catch(() => null);
        setJobs(sys?.gril_jobs?.jobs || []);
      } else {
        setJobs([]);
      }
    } catch (ex) {
      setErr((ex as Error).message);
    } finally {
      setLoading(false);
    }
  }, [token, canLabel]);

  useEffect(() => {
    void reload();
  }, [reload]);

  const incompleteFormalisation = useMemo(
    () => metrics.filter((m) => m.formalisation && m.formalisation.complete === false).slice(0, 40),
    [metrics],
  );
  const incompleteExtended = useMemo(
    () =>
      metrics
        .filter((m) => m.gril_extended && m.formalisation && m.formalisation.complete === false)
        .slice(0, 20),
    [metrics],
  );

  if (authLoading || entitlementsLoading) {
    return (
      <section className="settings-page" data-testid="org-gril-page">
        <Skeleton rows={5} />
      </section>
    );
  }

  if (!orgOk) {
    return (
      <section className="settings-page" data-testid="org-gril-page">
        <p className="page-kicker">Organisation</p>
        <h1>GRIL</h1>
        <div className="panel settings-panel">
          <p className="muted">Sign in to a research desk to open GRIL for this organisation.</p>
          <div className="row gap" style={{ marginTop: 12 }}>
            <Link to="/login" state={{ from: "/org/gril" }} className="btn-primary">
              Log in
            </Link>
            <Link to="/org/settings" className="btn">
              Organisation settings
            </Link>
          </div>
        </div>
      </section>
    );
  }

  if (!canLabel) {
    return (
      <section className="settings-page" data-testid="org-gril-page">
        <p className="page-kicker">Organisation</p>
        <h1>GRIL</h1>
        <div className="panel settings-panel" data-testid="org-gril-denied">
          <p className="muted">
            Guidance Labeling is not on this plan. Ask an owner to enable labeling or the GRIL
            extended seat.
          </p>
          <Link to="/org/settings" className="btn">
            Organisation settings
          </Link>
        </div>
      </section>
    );
  }

  return (
    <section className="settings-page" data-testid="org-gril-page">
      <p className="page-kicker">Organisation</p>
      <h1>GRIL</h1>
      <p className="muted" style={{ maxWidth: "52rem" }}>
        GCI-Relevance Identification Layer for this desk: taxonomy formalisation, discovery and
        conditional review, and measurement jobs. GRIL routes statements; it does not replace the
        published GCI.
      </p>
      <div className="row gap" style={{ marginBottom: 16, flexWrap: "wrap" }}>
        <Link to="/labeling" className="btn">
          Guidance Labeling
        </Link>
        <Link to="/org/settings" className="btn-ghost">
          Organisation settings
        </Link>
        {canRunOps ? (
          <Link to="/admin?section=system#gril-ops" className="btn-ghost">
            Platform System jobs
          </Link>
        ) : null}
        <button type="button" className="btn-ghost" onClick={() => void reload()} disabled={loading}>
          Refresh
        </button>
      </div>
      {msg ? <p data-testid="org-gril-msg">{msg}</p> : null}
      {err ? (
        <p className="error" data-testid="org-gril-err">
          {err}
        </p>
      ) : null}

      {loading && !status ? (
        <Skeleton rows={4} />
      ) : (
        <>
          <div className="panel settings-panel" id="gril-overview" data-testid="org-gril-overview">
            <h2 style={{ marginTop: 0 }}>Overview</h2>
            <div className="metrics">
              <div className="metric">
                <div className="label">Taxonomy version</div>
                <div className="value" style={{ fontSize: 16 }}>
                  {status?.taxonomy_version || "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Published algorithm</div>
                <div className="value" style={{ fontSize: 16 }}>
                  {status?.publish_path?.published_algorithm_id || "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Qual 80/20 approved</div>
                <div className="value" style={{ fontSize: 16 }}>
                  {status?.publish_path?.qual_composite_publish_approved ? "Yes" : "No"}
                </div>
              </div>
              <div className="metric">
                <div className="label">GRIL core</div>
                <div className="value" style={{ fontSize: 16 }}>
                  {flags.INTELLENS_GRIL ? "On" : "Off"}
                </div>
              </div>
              <div className="metric">
                <div className="label">GRIL extended</div>
                <div className="value" style={{ fontSize: 16 }}>
                  {flags.INTELLENS_GRIL_EXTENDED ? "On" : "Off"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Open GRIL queue</div>
                <div className="value" style={{ fontSize: 16 }}>
                  {queue.length}
                </div>
              </div>
            </div>
            {status?.publish_path?.note ? (
              <p className="muted" style={{ fontSize: 13, marginTop: 12 }}>
                {status.publish_path.note}
              </p>
            ) : null}
          </div>

          <div className="panel settings-panel" id="gril-taxonomy" data-testid="org-gril-taxonomy">
            <h2 style={{ marginTop: 0 }}>Taxonomy</h2>
            <div className="metrics">
              <div className="metric">
                <div className="label">Parameters</div>
                <div className="value" style={{ fontSize: 18 }}>
                  {status?.metric_count ?? "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Formalisation complete</div>
                <div className="value" style={{ fontSize: 18 }}>
                  {status?.formalisation_complete ?? "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Formalisation incomplete</div>
                <div className="value" style={{ fontSize: 18 }}>
                  {status?.formalisation_incomplete ?? "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Unsigned formula links</div>
                <div className="value" style={{ fontSize: 18 }}>
                  {status?.unsigned_formula_links ?? "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Retirement candidates</div>
                <div className="value" style={{ fontSize: 18 }}>
                  {status?.retirement_candidates ?? "—"}
                </div>
              </div>
              <div className="metric">
                <div className="label">Formula sign-offs</div>
                <div className="value" style={{ fontSize: 18 }}>
                  {status?.formula_signoff_count ?? "—"}
                </div>
              </div>
            </div>
            {status?.last_review ? (
              <p className="muted" style={{ fontSize: 13, marginTop: 12 }}>
                Last review {status.last_review.at || "—"} by {status.last_review.by || "—"}.
                {status.last_review.note ? ` ${status.last_review.note}` : ""}
              </p>
            ) : (
              <p className="muted" style={{ fontSize: 13, marginTop: 12 }}>
                No quarterly taxonomy review recorded yet.
              </p>
            )}
            {incompleteFormalisation.length > 0 ? (
              <>
                <h3>Incomplete formalisation</h3>
                <table className="admin-table">
                  <thead>
                    <tr>
                      <th>Parameter</th>
                      <th>Layer</th>
                      <th>Extended</th>
                      <th>Sign-off</th>
                    </tr>
                  </thead>
                  <tbody>
                    {incompleteFormalisation.map((m) => (
                      <tr key={m.id}>
                        <td>
                          {metricDisplayName(m.id)}
                          <div className="muted" style={{ fontSize: 12 }}>
                            <code>{m.id}</code>
                          </div>
                        </td>
                        <td>{m.formalisation?.layer || "—"}</td>
                        <td>{m.gril_extended ? "Yes" : "No"}</td>
                        <td>
                          <button
                            type="button"
                            className="btn-ghost"
                            disabled={!token || signing === m.id}
                            data-testid={`org-gril-signoff-${m.id}`}
                            onClick={() => {
                              if (!token) return;
                              setSigning(m.id);
                              setErr(null);
                              void postTaxonomyFormulaSignoff(m.id, {
                                by: user?.email || user?.id || "reviewer",
                                note: "Signed from organisation GRIL page",
                              })
                                .then(() => {
                                  setMsg(`Formula link signed for ${metricDisplayName(m.id)}`);
                                  return reload();
                                })
                                .catch((ex) => setErr((ex as Error).message))
                                .finally(() => setSigning(null));
                            }}
                          >
                            {signing === m.id ? "Saving…" : "Sign formula"}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {incompleteExtended.length > 0 ? (
                  <p className="muted" style={{ fontSize: 12 }}>
                    Including {incompleteExtended.length} extended (§5) parameters still thin on
                    formalisation.
                  </p>
                ) : null}
              </>
            ) : (
              <p className="muted">Every catalog parameter has a complete formalisation block, or none are loaded.</p>
            )}
          </div>

          <div className="panel settings-panel" id="gril-queue" data-testid="org-gril-queue">
            <h2 style={{ marginTop: 0 }}>Discovery and conditional queue</h2>
            <p className="muted">
              Taxonomy discovery and conditional-pending items. H1/H2 confirmation stays on Guidance
              Labeling.
            </p>
            {queue.length === 0 ? (
              <p className="muted">No open discovery or conditional items.</p>
            ) : (
              <table className="admin-table">
                <thead>
                  <tr>
                    <th>Company</th>
                    <th>Kind</th>
                    <th>Metric</th>
                    <th>Status</th>
                    <th>Open</th>
                  </tr>
                </thead>
                <tbody>
                  {queue.slice(0, 50).map((item) => (
                    <tr key={item.id}>
                      <td>
                        <code>{item.company_id}</code>
                      </td>
                      <td>{item.kind}</td>
                      <td>{item.metric ? metricDisplayName(String(item.metric)) : "—"}</td>
                      <td>{item.status}</td>
                      <td>
                        {item.company_id ? (
                          <Link to={`/labeling/${encodeURIComponent(String(item.company_id))}`}>
                            Label
                          </Link>
                        ) : (
                          "—"
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          <div className="panel settings-panel" id="gril-ops" data-testid="org-gril-ops">
            <h2 style={{ marginTop: 0 }}>Measurement jobs</h2>
            <p className="muted">
              Same work as the CLI. In-process runners. Does not move published GCI.
            </p>
            {!canRunOps ? (
              <p className="muted">
                Running jobs needs a platform ops seat. Taxonomy status and the queue above are
                available on this desk. CLI:
              </p>
            ) : null}
            <table className="admin-table">
              <thead>
                <tr>
                  <th>Job</th>
                  <th>CLI</th>
                  <th>Run</th>
                </tr>
              </thead>
              <tbody>
                {(jobs.length
                  ? jobs
                  : [
                      {
                        id: "taxonomy_status",
                        label: "Taxonomy governance status",
                        command: "python -m app.jobs.taxonomy_governance status",
                        href: "/org/gril#gril-taxonomy",
                        description: "Formalisation and publish-path guard.",
                      },
                      {
                        id: "gril_eval",
                        label: "GRIL golden eval",
                        command: "python -m app.jobs.gril_eval",
                        href: "/org/gril#gril-ops",
                        description: "Recall / precision / field accuracy.",
                      },
                      {
                        id: "gril_sweep",
                        label: "No-detection sweep (5%)",
                        command: "python -m app.jobs.gril_ops sweep --sample 0.05",
                        href: "/org/gril#gril-ops",
                        description: "Sample no-detection companies.",
                      },
                      {
                        id: "gril_baseline",
                        label: "Cost / latency baseline",
                        command: "python -m app.jobs.gril_ops baseline --record",
                        href: "/org/gril#gril-ops",
                        description: "Record store-read baseline.",
                      },
                      {
                        id: "extract_compare_ready",
                        label: "Extract model-compare ready",
                        command: "python -m app.jobs.extract_model_compare ready",
                        href: "/org/gril#gril-ops",
                        description: "Bedrock / Gemini quota check.",
                      },
                    ]
                ).map((job) => (
                  <tr key={job.id} id={`gril-job-${job.id}`}>
                    <td>
                      <div>{job.label}</div>
                      <div className="muted" style={{ fontSize: 12 }}>
                        {job.description}
                      </div>
                    </td>
                    <td>
                      <code style={{ fontSize: 12 }}>{job.command}</code>
                    </td>
                    <td>
                      {canRunOps ? (
                        <button
                          type="button"
                          className="btn-ghost"
                          data-testid={`org-gril-run-${job.id}`}
                          disabled={!token || running === job.id}
                          onClick={() => {
                            if (!token) return;
                            setRunning(job.id);
                            setErr(null);
                            void runAdminGrilJob(job.id, token)
                              .then((res) => {
                                setResult({ job: job.id, ...(res.result || res) });
                                setMsg(`Ran ${job.label}`);
                              })
                              .catch((ex) => setErr((ex as Error).message))
                              .finally(() => setRunning(null));
                          }}
                        >
                          {running === job.id ? "Running…" : "Run"}
                        </button>
                      ) : (
                        <span className="muted">Platform ops</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {result ? (
              <pre
                data-testid="org-gril-result"
                style={{
                  maxHeight: 280,
                  overflow: "auto",
                  fontSize: 12,
                  background: "var(--paper-2, #f6f4ef)",
                  padding: 12,
                }}
              >
                {JSON.stringify(result, null, 2)}
              </pre>
            ) : null}
          </div>
        </>
      )}
    </section>
  );
}
