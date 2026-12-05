import type { MetricRelevance } from "../lib/api";
import { formatScore, metricDisplayName } from "../lib/score";

type Props = {
  relevance?: MetricRelevance | null;
  /** Fallback when relevance is absent (older payloads). */
  byMetric?: Record<string, number>;
  contextMetrics?: Record<string, number>;
  periodsByMetric?: Record<string, number>;
};

function gapLabel(reason?: string): string {
  if (reason === "pending_guidance_cite") return "Pending promise cite";
  if (reason === "thin_context") return "Thin (context only)";
  return "Not scored yet";
}

/** Sector-aware metric GCI board: drives the level / context / coverage gaps. */
export default function MetricBoard({
  relevance,
  byMetric = {},
  contextMetrics = {},
  periodsByMetric = {},
}: Props) {
  const scored =
    relevance?.scored?.length
      ? relevance.scored
      : Object.entries(byMetric).map(([metric, gci]) => ({
          metric,
          display_name: metricDisplayName(metric),
          gci,
          periods: periodsByMetric[metric] ?? 0,
          sector_tagged: false,
          role: "composite",
        }));
  const context =
    relevance?.context?.length
      ? relevance.context
      : Object.entries(contextMetrics).map(([metric, gci]) => ({
          metric,
          display_name: metricDisplayName(metric),
          gci,
          periods: periodsByMetric[metric] ?? 0,
          sector_tagged: false,
          role: "context",
        }));
  const gaps = relevance?.gaps ?? [];

  return (
    <div className="metric-board" data-testid="metric-board">
      <p className="muted metric-board__lede">
        Company GCI weights these metric GCIs. A thin metric stays context. Missing sector metrics are
        coverage gaps, not delivery misses.
      </p>

      <h3 className="metric-board__h">Drives the level</h3>
      {scored.length === 0 ? (
        <p className="muted" data-testid="metric-board-empty-scored">
          No composite metrics yet.
        </p>
      ) : (
        <ul className="about-list" data-testid="metric-board-scored">
          {scored.map((row) => (
            <li key={row.metric}>
              <strong>{row.display_name || metricDisplayName(row.metric)}</strong>
              {row.sector_tagged ? <span className="metric-board__tag"> · sector</span> : null}
              {" · "}
              {row.periods ?? 0} closed · {formatScore(row.gci ?? null)}
            </li>
          ))}
        </ul>
      )}

      <h3 className="metric-board__h">Context (one period)</h3>
      {context.length === 0 ? (
        <p className="muted" data-testid="metric-board-empty-context">
          None.
        </p>
      ) : (
        <ul className="about-list" data-testid="metric-board-context">
          {context.map((row) => (
            <li key={row.metric} className="muted">
              {row.display_name || metricDisplayName(row.metric)} · {row.periods ?? 0} closed ·{" "}
              {formatScore(row.gci ?? null)}
            </li>
          ))}
        </ul>
      )}

      <h3 className="metric-board__h">Sector watchlist gaps</h3>
      {gaps.length === 0 ? (
        <p className="muted" data-testid="metric-board-empty-gaps">
          No sector coverage gaps on the watchlist.
        </p>
      ) : (
        <ul className="about-list" data-testid="metric-board-gaps">
          {gaps.map((row) => (
            <li key={row.metric}>
              {row.display_name || metricDisplayName(row.metric)} · {gapLabel(row.gap_reason)}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
