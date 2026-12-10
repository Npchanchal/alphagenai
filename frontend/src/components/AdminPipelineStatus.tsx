import { useEffect, useMemo } from "react";
import type { AdminSystemStatus } from "../lib/api";

type Props = {
  system: AdminSystemStatus;
  onRefresh: () => void;
};

const JOB_LABEL: Record<string, string> = {
  india_coverage: "India coverage",
  us_coverage: "US coverage",
  guidance_review: "Guidance review",
  filing_archive: "Filing archive",
  gci_refresh: "GCI refresh",
  pipeline_daily: "Pipeline daily",
};

function budgetLine(budgets: Record<string, { used?: number; cap?: number }> | undefined): string {
  if (!budgets) return "";
  return Object.entries(budgets)
    .map(([k, v]) => `${k.replace(/_/g, " ")} ${v.used ?? 0}/${v.cap ?? "—"}`)
    .join(" · ");
}

function RunCard({
  title,
  running,
  lines,
}: {
  title: string;
  running?: boolean;
  lines: string[];
}) {
  return (
    <div
      className="admin-pipeline-card"
      data-testid={`admin-pipeline-card-${title.toLowerCase().replace(/\s+/g, "-")}`}
      style={{
        border: "1px solid var(--hairline, #ddd)",
        padding: "12px 14px",
        minWidth: 0,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", gap: 8, marginBottom: 6 }}>
        <strong>{title}</strong>
        <span className={running ? "" : "muted"} style={{ fontSize: 12 }}>
          {running ? "Running" : "Idle"}
        </span>
      </div>
      {lines.map((line) => (
        <p key={line} className="muted" style={{ margin: "2px 0", fontSize: 13 }}>
          {line}
        </p>
      ))}
    </div>
  );
}

function summaryLine(run: Record<string, unknown>): string {
  const parts: string[] = [];
  if (run.processed != null) parts.push(`${run.processed} processed`);
  if (run.new_filings != null) parts.push(`${run.new_filings} new filings`);
  if (run.bound_rows != null) parts.push(`${run.bound_rows} bound`);
  if (run.uploaded != null) parts.push(`${run.uploaded} uploaded`);
  if (run.failed != null && Number(run.failed) > 0) parts.push(`${run.failed} failed`);
  if (run.stopped) parts.push(`stopped: ${String(run.stopped)}`);
  if (run.market_id) parts.push(`market ${String(run.market_id)}`);
  if (run.pending_new != null) parts.push(`${run.pending_new} pending docs`);
  if (run.extract_batches != null) parts.push(`${run.extract_batches} extract batches`);
  return parts.join(" · ") || "—";
}

export default function AdminPipelineStatus({ system, onRefresh }: Props) {
  const india = system.india_coverage || {};
  const us = system.us_coverage || {};
  const archive = system.filing_archive || {};
  const refresh = system.gci_refresh || {};
  const pipe = system.pipeline || { live: {}, recent_runs: [] };
  const live = pipe.live || {};

  const busy = Boolean(
    india.running ||
      us.running ||
      archive.running ||
      live.india_coverage?.running ||
      live.us_coverage?.running ||
      live.filing_archive?.running ||
      live.pipeline_daily?.running,
  );

  useEffect(() => {
    if (!busy) return;
    const id = window.setInterval(() => onRefresh(), 15_000);
    return () => window.clearInterval(id);
  }, [busy, onRefresh]);

  const recent = useMemo(() => pipe.recent_runs || [], [pipe.recent_runs]);

  const indiaLines = [
    india.running || live.india_coverage?.running
      ? `Walk ${String(india.done ?? live.india_coverage?.done ?? 0)} of ${String(india.total ?? live.india_coverage?.total ?? india.cohort_size ?? "—")}${
          india.current || live.india_coverage?.current
            ? ` · current ${String(india.current || live.india_coverage?.current)}`
            : ""
        }`
      : `Searched today ${String(india.searched_today ?? "—")} of ${String(india.cohort_size ?? "—")}`,
    india.lookback_reached != null
      ? `Lookback reached ${String(india.lookback_reached)} · remaining ${String(india.lookback_remaining ?? "—")}`
      : "",
    budgetLine(india.budgets_today as Record<string, { used?: number; cap?: number }> | undefined),
    india.finished_at ? `Last finish ${String(india.finished_at)}${india.stopped ? ` (${String(india.stopped)})` : ""}` : "",
  ].filter(Boolean);

  const usLines = [
    us.running || live.us_coverage?.running
      ? `Walk ${String(us.done ?? live.us_coverage?.done ?? 0)} of ${String(us.total ?? live.us_coverage?.total ?? us.cohort_size ?? "—")}`
      : `Cohort ${String(us.cohort_size ?? "—")}`,
    us.finished_at ? `Last finish ${String(us.finished_at)}${us.stopped ? ` (${String(us.stopped)})` : ""}` : "",
  ].filter(Boolean);

  const archiveLines = [
    archive.configured
      ? `${String(archive.archived ?? 0)} archived · ${String(archive.pending ?? 0)} pending`
      : "S3 archive not configured",
    archive.running && archive.progress
      ? `Upload ${String(archive.progress.uploaded ?? 0)} · failed ${String(archive.progress.failed ?? 0)}`
      : archive.last_run
        ? `Last run ${String(archive.last_run.finished_at)} · uploaded ${String(archive.last_run.uploaded)} · failed ${String(archive.last_run.failed)}`
        : "No archive run recorded",
  ];

  const review = system.guidance_review;
  const reviewLines = [
    review.ran
      ? `Last ran ${review.date} for ${review.market_id}. Bound ${review.bound_rows ?? 0} rows.`
      : "Guidance review has not recorded a run.",
    review.at ? `At ${review.at}` : "",
  ].filter(Boolean);

  const refreshLines = [
    refresh.as_of
      ? `Last refresh ${String(refresh.as_of)} · pending ${String(refresh.pending_new ?? "—")} · extract batches ${String(refresh.extract_batches ?? "—")}`
      : "No refresh recorded on this volume.",
    refresh.interval_hours != null ? `Cadence ${String(refresh.interval_hours)}h` : "",
  ].filter(Boolean);

  return (
    <div data-testid="admin-pipeline-status">
      <h3 style={{ marginTop: 0 }}>Pipeline / cron</h3>
      <p className="muted">
        Live progress from the shared data volume (API + worker). Cards refresh every 15s while a job is
        running.
        {busy ? " A job is in progress." : ""}
      </p>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: 12,
          marginBottom: 20,
        }}
      >
        <RunCard title="India coverage" running={Boolean(india.running || live.india_coverage?.running)} lines={indiaLines} />
        <RunCard title="US coverage" running={Boolean(us.running || live.us_coverage?.running)} lines={usLines} />
        <RunCard title="Guidance review" running={false} lines={reviewLines} />
        <RunCard title="Filing archive" running={Boolean(archive.running || live.filing_archive?.running)} lines={archiveLines} />
        <RunCard title="GCI refresh" running={false} lines={refreshLines} />
      </div>

      <h3>Recent runs</h3>
      <p className="muted">Finished job summaries written by the worker and API (last 40).</p>
      {recent.length === 0 ? (
        <p className="muted">No finished runs on this volume yet.</p>
      ) : (
        <table className="admin-table" data-testid="admin-pipeline-runs">
          <thead>
            <tr>
              <th>Job</th>
              <th>Finished</th>
              <th>Ok</th>
              <th>Processing</th>
            </tr>
          </thead>
          <tbody>
            {recent.map((run, idx) => {
              const id = String(run.job_id || "job");
              return (
                <tr key={`${id}-${String(run.finished_at)}-${idx}`}>
                  <td>{JOB_LABEL[id] || String(run.label || id)}</td>
                  <td>{String(run.finished_at || "—")}</td>
                  <td>{run.ok === false ? "No" : "Yes"}</td>
                  <td className="muted">{summaryLine(run)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
