import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  fetchLabelBoard,
  postLabelingQueue,
  type LabelBoardAction,
  type LabelBoardRow,
} from "../lib/api";
import { canAcceptRole } from "../lib/seatLanding";
import { useAuth } from "../lib/auth";
import { formatScore } from "../lib/score";
import { useI18n } from "../i18n";
import Toast from "./Toast";

type Props = {
  selectedCompanyId: string;
  onSelectCompany: (id: string) => void;
};

function roleSees(action: LabelBoardAction, role: string, canAccept: boolean): boolean {
  if (action.role === "any") return true;
  if (action.role === "labeler") {
    return ["labeler", "analyst", "reviewer", "admin", "owner"].includes(role);
  }
  if (action.role === "reviewer") return canAccept;
  if (action.role === "steward") return ["admin", "owner", "reviewer"].includes(role);
  return true;
}

function qualityLabel(q?: string | null): string {
  switch ((q || "").toLowerCase()) {
    case "hand_labeled":
      return "Hand-labeled";
    case "extracted_verified":
      return "Extract verified";
    case "demo_structured":
      return "Sample data";
    case "listing_provisional":
      return "Listing only";
    case "market_scaffold":
      return "Out of scope";
    default:
      return q ? q.replace(/_/g, " ") : "—";
  }
}

/** Stock × stage matrix with role-tagged next actions. Owner: /labeling. */
export default function LabelingBoard({ selectedCompanyId, onSelectCompany }: Props) {
  const { t } = useI18n();
  const { user } = useAuth();
  const role = (user?.role || "").toLowerCase();
  const canAccept = canAcceptRole(role);
  const [rows, setRows] = useState<LabelBoardRow[]>([]);
  const [stages, setStages] = useState<{ id: string; label: string }[]>([]);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [note, setNote] = useState("");
  const [total, setTotal] = useState(0);
  const [stageFilter, setStageFilter] = useState<string>("");
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      const res = await fetchLabelBoard({
        limit: 200,
        stage: stageFilter || undefined,
      });
      setRows(res.rows || []);
      setStages(res.stages || []);
      setCounts(res.counts_by_stage || {});
      setNote(res.note || "");
      setTotal(res.total ?? res.count ?? 0);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }, [stageFilter]);

  useEffect(() => {
    void reload();
  }, [reload]);

  const filtered = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return rows;
    return rows.filter(
      (r) =>
        r.ticker.toLowerCase().includes(needle) ||
        r.name.toLowerCase().includes(needle) ||
        r.company_id.toLowerCase().includes(needle),
    );
  }, [rows, q]);

  async function queueCompany(companyId: string) {
    try {
      await postLabelingQueue({
        company_id: companyId,
        priority: "high",
        note: "Board request",
      });
      setToast(t("ui.LabelingBoard.queued"));
      await reload();
    } catch (e) {
      setToast((e as Error).message);
    }
  }

  return (
    <div className="panel desk-panel label-board" data-testid="labeling-board">
      <Toast message={toast} onDismiss={() => setToast(null)} />
      <header className="label-board__head">
        <div>
          <h2 style={{ marginTop: 0, marginBottom: 6 }}>{t("ui.LabelingBoard.title")}</h2>
          <p className="muted" style={{ margin: 0, maxWidth: "58ch", lineHeight: 1.45 }}>
            {note || t("ui.LabelingBoard.lede")}
          </p>
        </div>
        <div className="label-board__role" data-testid="labeling-board-role">
          <span className="pill">{role || "guest"}</span>
          <span className="muted" style={{ fontSize: 12 }}>
            {canAccept ? t("ui.LabelingBoard.roleReviewer") : t("ui.LabelingBoard.roleLabeler")}
          </span>
        </div>
      </header>

      <div className="label-board__filters" role="toolbar" aria-label={t("ui.LabelingBoard.filterAria")}>
        <button
          type="button"
          className={`label-board__chip${!stageFilter ? " is-active" : ""}`}
          onClick={() => setStageFilter("")}
        >
          {t("ui.LabelingBoard.all")} ({total})
        </button>
        {stages
          .filter((s) => s.id !== "scaffold")
          .map((s) => (
            <button
              key={s.id}
              type="button"
              className={`label-board__chip label-board__chip--${s.id}${
                stageFilter === s.id ? " is-active" : ""
              }`}
              onClick={() => setStageFilter(stageFilter === s.id ? "" : s.id)}
            >
              {s.label} ({counts[s.id] ?? 0})
            </button>
          ))}
        <input
          className="label-board__search"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder={t("ui.LabelingBoard.search")}
          aria-label={t("ui.LabelingBoard.search")}
          data-testid="labeling-board-search"
        />
        <button type="button" className="btn-ghost" onClick={() => void reload()} disabled={busy}>
          {busy ? t("ui.LabelingBoard.refreshing") : t("ui.LabelingBoard.refresh")}
        </button>
      </div>

      {error ? <p className="error">{error}</p> : null}

      <div className="label-board__table-wrap">
        <table className="admin-table label-board__table" data-testid="labeling-board-table">
          <thead>
            <tr>
              <th>{t("ui.LabelingBoard.colCompany")}</th>
              <th>{t("ui.LabelingBoard.colStage")}</th>
              <th>{t("ui.LabelingBoard.colQuality")}</th>
              <th>{t("ui.LabelingBoard.colTier")}</th>
              <th>{t("ui.LabelingBoard.colDepth")}</th>
              <th>{t("ui.LabelingBoard.colDrafts")}</th>
              <th>{t("ui.LabelingBoard.colActions")}</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((r) => {
              const selected = r.company_id === selectedCompanyId;
              const actions = (r.actions || []).filter((a) => roleSees(a, role, canAccept));
              const draftN = r.drafts?.draft ?? 0;
              const subN = r.drafts?.submitted ?? 0;
              return (
                <tr
                  key={r.company_id}
                  className={selected ? "is-selected" : undefined}
                  data-testid={`label-board-row-${r.company_id}`}
                  data-stage={r.stage}
                >
                  <td>
                    <button
                      type="button"
                      className="label-board__pick"
                      onClick={() => onSelectCompany(r.company_id)}
                    >
                      <strong>{r.ticker}</strong>
                      <span className="muted"> {r.name}</span>
                    </button>
                    {r.gci_score != null ? (
                      <div className="muted" style={{ fontSize: 12 }}>
                        GCI {formatScore(r.gci_score)}
                        {r.as_of ? ` · as of ${String(r.as_of).slice(0, 10)}` : ""}
                      </div>
                    ) : null}
                  </td>
                  <td>
                    <span className={`pill label-board__stage label-board__stage--${r.stage}`}>
                      {r.stage_label}
                    </span>
                    {r.queue_priority === "high" ? (
                      <span className="pill high" style={{ marginLeft: 6 }}>
                        {t("ui.DeskPage.labeling.priorityHigh")}
                      </span>
                    ) : null}
                  </td>
                  <td>{qualityLabel(r.data_quality)}</td>
                  <td>
                    {r.confidence_tier ? (
                      <span className="pill">{r.confidence_tier}</span>
                    ) : (
                      "—"
                    )}
                    {r.rankable ? (
                      <span className="muted" style={{ marginLeft: 6, fontSize: 12 }}>
                        {t("ui.LabelingBoard.rankable")}
                      </span>
                    ) : null}
                  </td>
                  <td className="muted" style={{ fontSize: 13 }}>
                    {r.closed_periods ?? 0}×{r.metrics_scored ?? 0}
                  </td>
                  <td className="muted" style={{ fontSize: 13 }}>
                    {draftN || subN
                      ? t("ui.LabelingBoard.draftCounts", { draft: draftN, submitted: subN })
                      : "—"}
                  </td>
                  <td>
                    <div className="label-board__actions">
                      {actions.map((a) => {
                        if (a.id === "queue") {
                          return (
                            <button
                              key={a.id}
                              type="button"
                              className="btn-ghost"
                              onClick={() => void queueCompany(r.company_id)}
                            >
                              {a.label}
                            </button>
                          );
                        }
                        if (a.href.startsWith("/labeling")) {
                          return (
                            <button
                              key={a.id}
                              type="button"
                              className={
                                a.role === "reviewer" || a.id === "label" || a.id === "continue"
                                  ? "btn-primary"
                                  : "btn-ghost"
                              }
                              onClick={() => onSelectCompany(r.company_id)}
                            >
                              {a.label}
                            </button>
                          );
                        }
                        return (
                          <Link key={a.id} className="btn-ghost" to={a.href}>
                            {a.label}
                          </Link>
                        );
                      })}
                    </div>
                  </td>
                </tr>
              );
            })}
            {!filtered.length && !busy ? (
              <tr>
                <td colSpan={7} className="muted">
                  {t("ui.LabelingBoard.empty")}
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </div>
  );
}
