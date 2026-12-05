import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  fetchLabelCandidates,
  fetchLabelDrafts,
  postLabelCandidatePromote,
  postLabelDraft,
  postLabelDraftAction,
  postLabelImportCsv,
  type LabelAiCandidate,
  type LabelDraft,
  withRateLimitRetry,
} from "../lib/api";
import { trackEvent } from "../lib/analytics";
import { useSourceViewer } from "../lib/SourceViewerContext";
import { withTextHighlight } from "../lib/sourceHighlight";
import { metricDisplayName, metricUnit } from "../lib/score";
import { useI18n } from "../i18n";
import Toast from "./Toast";

const METRICS = [
  "revenue_growth_pct",
  "ebitda_margin_pct",
  "pat_growth_pct",
  "volume_growth_pct",
  "capex",
];

const PERIODS = ["FY24", "FY25", "FY26", "Q1FY26", "Q2FY26", "Q3FY26", "Q4FY26"];

type Edits = {
  period?: string;
  guided_low?: string;
  guided_high?: string;
  actual_value?: string;
};

type Props = {
  companyId: string;
  /** review = AI matrix + drafts; hand = blank form only */
  mode?: "review" | "hand";
  companyLabel?: string;
};

function statusLabel(status: string): string {
  switch (status) {
    case "draft":
      return "Draft";
    case "submitted":
      return "Awaiting review";
    case "accepted":
      return "Accepted";
    case "rejected":
      return "Needs changes";
    default:
      return status.replace(/_/g, " ");
  }
}

function draftReadyToSubmit(d: LabelDraft): boolean {
  return Boolean(d.source_url?.trim() && d.quote_span?.trim());
}

function formatBand(d: {
  guided_low?: number | null;
  guided_high?: number | null;
  guided_value?: number | null;
}): string {
  const low = d.guided_low;
  const high = d.guided_high;
  if (low != null && high != null) {
    return low === high ? String(low) : `${low}–${high}`;
  }
  if (low != null) return String(low);
  if (high != null) return String(high);
  if (d.guided_value != null) return String(d.guided_value);
  return "—";
}

function sourceFor(c: LabelAiCandidate): { url: string; quote: string } {
  const url = (c.guidance_source_url || c.source_url || "").trim();
  const quote = (c.guidance_quote || c.quote_span || c.guided_text || "").trim();
  return { url, quote };
}

/** AI extract review matrix + hand-label drafts. Owner: /labeling/:companyId. */
export default function LabelWorkbench({
  companyId,
  mode = "review",
  companyLabel,
}: Props) {
  const { t } = useI18n();
  const { openSource } = useSourceViewer();
  const [candidates, setCandidates] = useState<LabelAiCandidate[]>([]);
  const [skipped, setSkipped] = useState<Set<string>>(() => new Set());
  const [editingId, setEditingId] = useState<string | null>(null);
  const [edits, setEdits] = useState<Edits>({});
  const [drafts, setDrafts] = useState<LabelDraft[]>([]);
  const [toast, setToast] = useState<string | null>(null);
  const [toastTone, setToastTone] = useState<"info" | "good" | "bad">("info");
  const [busy, setBusy] = useState(false);
  const [csv, setCsv] = useState("");
  const [statusFilter, setStatusFilter] = useState<"all" | "draft" | "submitted">("all");
  const [form, setForm] = useState({
    company_id: companyId,
    period: "FY25",
    metric: "revenue_growth_pct",
    guided_low: "",
    guided_high: "",
    actual_value: "",
    guided_text: "",
    quote_span: "",
    source_url: "",
    source_ref: "",
  });

  const unitHint = metricUnit(form.metric);
  const unitSuffix = unitHint === "pct" ? "%" : unitHint ? ` (${unitHint})` : "";
  const citeReady = Boolean(form.source_url.trim() && form.quote_span.trim());
  const numbersReady = Boolean(form.guided_low || form.guided_high || form.guided_text.trim());
  const companyReady = Boolean(form.company_id.trim());
  const displayLabel = companyLabel || companyId.toUpperCase();

  const visibleCandidates = useMemo(
    () => candidates.filter((c) => !skipped.has(c.candidate_id)),
    [candidates, skipped],
  );

  const filteredDrafts = useMemo(() => {
    if (statusFilter === "all") return drafts;
    return drafts.filter((d) => d.status === statusFilter);
  }, [drafts, statusFilter]);

  const reload = useCallback(async () => {
    const cid = companyId;
    if (mode === "hand") {
      const d = await withRateLimitRetry(() => fetchLabelDrafts({ companyId: cid }));
      setDrafts(d.drafts || []);
      setCandidates([]);
      return;
    }
    const [d, c] = await Promise.all([
      withRateLimitRetry(() => fetchLabelDrafts({ companyId: cid })),
      withRateLimitRetry(() =>
        fetchLabelCandidates(cid).catch(() => ({
          count: 0,
          candidates: [] as LabelAiCandidate[],
        })),
      ),
    ]);
    setDrafts(d.drafts || []);
    setCandidates(c.candidates || []);
  }, [companyId, mode]);

  useEffect(() => {
    setForm((f) => ({ ...f, company_id: companyId }));
    setSkipped(new Set());
    setEditingId(null);
  }, [companyId]);

  useEffect(() => {
    void reload().catch((e) => {
      setToastTone("bad");
      setToast((e as Error).message);
    });
  }, [reload]);

  function flash(message: string, tone: "info" | "good" | "bad" = "info") {
    setToastTone(tone);
    setToast(message);
  }

  async function onCreate(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      await postLabelDraft({
        company_id: form.company_id,
        period: form.period,
        metric: form.metric,
        guided_low: form.guided_low ? Number(form.guided_low) : null,
        guided_high: form.guided_high ? Number(form.guided_high) : null,
        actual_value: form.actual_value ? Number(form.actual_value) : null,
        guided_text: form.guided_text,
        quote_span: form.quote_span,
        source_url: form.source_url,
        source_ref: form.source_ref,
      });
      flash(
        citeReady ? t("ui.LabelWorkbench.draftSavedCite") : t("ui.LabelWorkbench.draftSaved"),
        "good",
      );
      setForm((f) => ({
        ...f,
        guided_low: "",
        guided_high: "",
        actual_value: "",
        guided_text: "",
        quote_span: "",
        source_url: "",
        source_ref: "",
      }));
      await reload();
    } catch (err) {
      flash((err as Error).message, "bad");
    } finally {
      setBusy(false);
    }
  }

  async function runAction(draftId: string, action: "submit" | "accept" | "reject") {
    setBusy(true);
    try {
      await postLabelDraftAction(draftId, action, action === "reject" ? "needs cite" : undefined);
      if (action === "submit") trackEvent("label_submit");
      flash(
        action === "submit"
          ? t("ui.LabelWorkbench.submitted")
          : action === "accept"
            ? t("ui.LabelWorkbench.accepted")
            : t("ui.LabelWorkbench.sentBack"),
        action === "reject" ? "info" : "good",
      );
      await reload();
    } catch (err) {
      flash((err as Error).message, "bad");
    } finally {
      setBusy(false);
    }
  }

  async function approveCandidate(c: LabelAiCandidate) {
    setBusy(true);
    try {
      const payload: Record<string, unknown> = {};
      if (editingId === c.candidate_id) {
        if (edits.period?.trim()) payload.period = edits.period.trim();
        if (edits.guided_low !== undefined && edits.guided_low !== "") {
          payload.guided_low = Number(edits.guided_low);
        }
        if (edits.guided_high !== undefined && edits.guided_high !== "") {
          payload.guided_high = Number(edits.guided_high);
        }
        if (edits.actual_value !== undefined && edits.actual_value !== "") {
          payload.actual_value = Number(edits.actual_value);
        }
      }
      await postLabelCandidatePromote({
        company_id: c.company_id || companyId,
        candidate_id: c.candidate_id,
        edits: Object.keys(payload).length ? payload : undefined,
      });
      flash(t("ui.LabelWorkbench.promoted"), "good");
      setEditingId(null);
      setEdits({});
      await reload();
    } catch (err) {
      flash((err as Error).message, "bad");
    } finally {
      setBusy(false);
    }
  }

  function openCandidateSource(c: LabelAiCandidate) {
    const { url, quote } = sourceFor(c);
    if (!url) {
      flash(t("ui.LabelWorkbench.noSourceUrl"), "info");
      return;
    }
    openSource({
      title: `${c.period} ${metricDisplayName(c.metric)}`,
      source_url: url,
      highlight_url: withTextHighlight(url, quote),
      quote,
    });
  }

  const draftsBlock = (
    <section className="label-wb__drafts" aria-labelledby="label-wb-drafts">
      <div className="label-wb__drafts-head">
        <h3 id="label-wb-drafts" style={{ margin: 0 }}>
          {t("ui.LabelWorkbench.draftsTitle")}
        </h3>
        <div className="label-wb__filters" role="group" aria-label={t("ui.LabelWorkbench.filterDrafts")}>
          {(
            [
              ["all", t("ui.LabelWorkbench.filterAll")],
              ["draft", t("ui.LabelWorkbench.filterDraftsOnly")],
              ["submitted", t("ui.LabelWorkbench.filterInReview")],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              className={`label-wb__filter${statusFilter === id ? " is-active" : ""}`}
              onClick={() => setStatusFilter(id)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {filteredDrafts.length === 0 ? (
        <p className="muted" data-testid="label-draft-empty">
          {t("ui.LabelWorkbench.draftsEmpty")}
        </p>
      ) : (
        <ul className="label-wb__draft-list" data-testid="label-draft-list">
          {filteredDrafts.map((d) => {
            const ready = draftReadyToSubmit(d);
            return (
              <li key={d.id} className="label-wb__draft" data-testid={`label-draft-${d.id}`}>
                <div className="label-wb__draft-main">
                  <div className="label-wb__draft-title">
                    <strong>
                      {d.period} · {metricDisplayName(d.metric)}
                    </strong>
                    <span className={`pill label-wb__status label-wb__status--${d.status}`}>
                      {statusLabel(d.status)}
                    </span>
                  </div>
                  <p className="muted label-wb__draft-meta">
                    Guided {formatBand(d)}
                    {d.actual_value != null ? ` · Actual ${d.actual_value}` : " · Actual pending"}
                    {!ready && d.status === "draft" ? " · Needs source + quote" : ""}
                  </p>
                  {d.quote_span ? <p className="label-wb__draft-quote">“{d.quote_span}”</p> : null}
                </div>
                <div className="label-wb__draft-actions">
                  {d.source_url ? (
                    <button
                      type="button"
                      className="btn-ghost"
                      onClick={() =>
                        openSource({
                          title: `${d.period} ${metricDisplayName(d.metric)}`,
                          source_url: d.source_url || "",
                          highlight_url: withTextHighlight(d.source_url || "", d.quote_span || ""),
                          quote: d.quote_span || "",
                        })
                      }
                    >
                      {t("ui.LabelWorkbench.openSource")}
                    </button>
                  ) : null}
                  {d.status === "draft" && (
                    <button
                      type="button"
                      className="btn-primary"
                      disabled={!ready || busy}
                      title={ready ? t("ui.LabelWorkbench.submitHint") : t("ui.LabelWorkbench.needCite")}
                      onClick={() => void runAction(d.id, "submit")}
                    >
                      {t("ui.LabelWorkbench.submit")}
                    </button>
                  )}
                  {d.status === "submitted" && (
                    <>
                      <button
                        type="button"
                        className="btn-primary"
                        disabled={busy}
                        onClick={() => void runAction(d.id, "accept")}
                      >
                        {t("ui.LabelWorkbench.accept")}
                      </button>
                      <button
                        type="button"
                        className="btn-ghost"
                        disabled={busy}
                        onClick={() => void runAction(d.id, "reject")}
                      >
                        {t("ui.LabelWorkbench.sendBack")}
                      </button>
                    </>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );

  const handForm = (
    <form className="label-wb__form" onSubmit={onCreate} data-testid="label-hand-form">
      <div className="label-wb__grid">
        <label>
          {t("ui.LabelWorkbench.company")}
          <input value={displayLabel} disabled readOnly data-testid="label-company-select" />
        </label>
        <label>
          {t("ui.LabelWorkbench.colPeriod")}
          <input
            list="label-wb-periods"
            value={form.period}
            onChange={(e) => setForm({ ...form, period: e.target.value })}
            placeholder="FY25"
            required
            data-testid="label-period"
          />
          <datalist id="label-wb-periods">
            {PERIODS.map((p) => (
              <option key={p} value={p} />
            ))}
          </datalist>
        </label>
        <label>
          {t("ui.LabelWorkbench.colMetric")}
          <select
            value={form.metric}
            onChange={(e) => setForm({ ...form, metric: e.target.value })}
            data-testid="label-metric"
          >
            {METRICS.map((m) => (
              <option key={m} value={m}>
                {metricDisplayName(m)}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="label-wb__grid label-wb__grid--nums">
        <label>
          {t("ui.LabelWorkbench.guidedLow")}
          {unitSuffix}
          <input
            inputMode="decimal"
            value={form.guided_low}
            onChange={(e) => setForm({ ...form, guided_low: e.target.value })}
            data-testid="label-guided-low"
          />
        </label>
        <label>
          {t("ui.LabelWorkbench.guidedHigh")}
          {unitSuffix}
          <input
            inputMode="decimal"
            value={form.guided_high}
            onChange={(e) => setForm({ ...form, guided_high: e.target.value })}
            data-testid="label-guided-high"
          />
        </label>
        <label>
          {t("ui.LabelWorkbench.colActual")}
          {unitSuffix}
          <input
            inputMode="decimal"
            value={form.actual_value}
            onChange={(e) => setForm({ ...form, actual_value: e.target.value })}
            data-testid="label-actual"
          />
        </label>
      </div>
      <label className="label-wb__full">
        {t("ui.LabelWorkbench.sourceUrl")}
        <input
          type="url"
          value={form.source_url}
          onChange={(e) => setForm({ ...form, source_url: e.target.value })}
          data-testid="label-source-url"
        />
      </label>
      <label className="label-wb__full">
        {t("ui.LabelWorkbench.quote")}
        <textarea
          value={form.quote_span}
          onChange={(e) => setForm({ ...form, quote_span: e.target.value })}
          rows={2}
          maxLength={200}
          data-testid="label-quote"
        />
      </label>
      <div className="label-wb__actions">
        <button type="submit" className="btn-primary" disabled={busy || !companyReady || !numbersReady}>
          {busy ? t("ui.LabelWorkbench.saving") : t("ui.LabelWorkbench.saveDraft")}
        </button>
      </div>
    </form>
  );

  if (mode === "hand") {
    return (
      <div className="panel desk-panel label-wb" data-testid="label-workbench">
        <Toast message={toast} tone={toastTone} onDismiss={() => setToast(null)} />
        <p className="muted">{t("ui.LabelWorkbench.addHandHint")}</p>
        {handForm}
        {draftsBlock}
      </div>
    );
  }

  return (
    <div className="panel desk-panel label-wb" data-testid="label-workbench">
      <Toast message={toast} tone={toastTone} onDismiss={() => setToast(null)} />

      <header className="label-wb__header">
        <div>
          <h2 style={{ marginTop: 0, marginBottom: 6 }}>{t("ui.LabelWorkbench.title")}</h2>
          <p className="muted label-wb__lede">{t("ui.LabelWorkbench.lede")}</p>
        </div>
      </header>

      <section className="label-wb__matrix-wrap" aria-labelledby="label-wb-matrix">
        <div className="label-wb__matrix-head">
          <h3 id="label-wb-matrix" style={{ margin: 0 }}>
            {t("ui.LabelWorkbench.matrixTitle")}
          </h3>
          <span className="muted" style={{ fontSize: 12 }}>
            {t("ui.LabelWorkbench.matrixCount", { n: visibleCandidates.length })}
          </span>
        </div>

        {visibleCandidates.length === 0 ? (
          <p className="muted" data-testid="label-candidates-empty">
            {t("ui.LabelWorkbench.matrixEmpty")}{" "}
            <Link to={`/labeling/${encodeURIComponent(companyId)}/hand`}>
              {t("ui.LabelWorkbench.addHandRow")}
            </Link>
            {" · "}
            <Link to={`/desk?tab=review&company=${encodeURIComponent(companyId)}`}>
              {t("ui.LabelWorkbench.openDeskReview")}
            </Link>
          </p>
        ) : (
          <div className="label-wb__table-wrap">
            <table className="admin-table label-wb__matrix" data-testid="label-candidates-table">
              <thead>
                <tr>
                  <th>{t("ui.LabelWorkbench.colPeriod")}</th>
                  <th>{t("ui.LabelWorkbench.colMetric")}</th>
                  <th>{t("ui.LabelWorkbench.colGuided")}</th>
                  <th>{t("ui.LabelWorkbench.colActual")}</th>
                  <th>{t("ui.LabelWorkbench.colQuote")}</th>
                  <th>{t("ui.LabelWorkbench.colSource")}</th>
                  <th>{t("ui.LabelWorkbench.colDecision")}</th>
                </tr>
              </thead>
              <tbody>
                {visibleCandidates.map((c) => {
                  const editing = editingId === c.candidate_id;
                  const { url } = sourceFor(c);
                  return (
                    <tr key={c.candidate_id} data-testid={`label-candidate-${c.candidate_id}`}>
                      <td>
                        {editing ? (
                          <input
                            value={edits.period ?? c.period}
                            onChange={(e) => setEdits((x) => ({ ...x, period: e.target.value }))}
                            aria-label={t("ui.LabelWorkbench.colPeriod")}
                          />
                        ) : (
                          c.period
                        )}
                      </td>
                      <td>{metricDisplayName(c.metric)}</td>
                      <td>
                        {editing ? (
                          <span className="label-wb__edit-band">
                            <input
                              inputMode="decimal"
                              value={edits.guided_low ?? String(c.guided_low ?? "")}
                              onChange={(e) =>
                                setEdits((x) => ({ ...x, guided_low: e.target.value }))
                              }
                              aria-label={t("ui.LabelWorkbench.colGuided")}
                              placeholder="low"
                            />
                            <span>–</span>
                            <input
                              inputMode="decimal"
                              value={edits.guided_high ?? String(c.guided_high ?? "")}
                              onChange={(e) =>
                                setEdits((x) => ({ ...x, guided_high: e.target.value }))
                              }
                              aria-label={t("ui.LabelWorkbench.colGuided")}
                              placeholder="high"
                            />
                          </span>
                        ) : (
                          formatBand(c)
                        )}
                      </td>
                      <td>
                        {editing ? (
                          <input
                            inputMode="decimal"
                            value={edits.actual_value ?? String(c.actual_value ?? "")}
                            onChange={(e) =>
                              setEdits((x) => ({ ...x, actual_value: e.target.value }))
                            }
                            aria-label={t("ui.LabelWorkbench.colActual")}
                            placeholder="—"
                          />
                        ) : c.actual_value != null ? (
                          String(c.actual_value)
                        ) : (
                          "—"
                        )}
                      </td>
                      <td className="label-wb__quote-cell">
                        {c.guided_text || c.quote_span ? (
                          <span title={c.guided_text || c.quote_span || ""}>
                            “{(c.quote_span || c.guided_text || "").slice(0, 80)}
                            {(c.guided_text || "").length > 80 ? "…" : ""}”
                          </span>
                        ) : (
                          "—"
                        )}
                      </td>
                      <td>
                        <button
                          type="button"
                          className="btn-ghost"
                          disabled={!url}
                          onClick={() => openCandidateSource(c)}
                        >
                          {t("ui.LabelWorkbench.openSource")}
                        </button>
                      </td>
                      <td>
                        <div className="label-wb__decision">
                          <button
                            type="button"
                            className="btn-primary"
                            disabled={busy}
                            onClick={() => void approveCandidate(c)}
                          >
                            {t("ui.LabelWorkbench.approve")}
                          </button>
                          <button
                            type="button"
                            className="btn-ghost"
                            onClick={() => {
                              if (editing) {
                                setEditingId(null);
                                setEdits({});
                              } else {
                                setEditingId(c.candidate_id);
                                setEdits({
                                  period: c.period,
                                  guided_low: c.guided_low != null ? String(c.guided_low) : "",
                                  guided_high: c.guided_high != null ? String(c.guided_high) : "",
                                  actual_value: c.actual_value != null ? String(c.actual_value) : "",
                                });
                              }
                            }}
                          >
                            {editing ? t("ui.LabelWorkbench.cancelEdit") : t("ui.LabelWorkbench.edit")}
                          </button>
                          <button
                            type="button"
                            className="btn-ghost"
                            onClick={() => setSkipped((prev) => new Set(prev).add(c.candidate_id))}
                          >
                            {t("ui.LabelWorkbench.skip")}
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {draftsBlock}

      <p className="label-wb__hand-link muted">
        <Link to={`/labeling/${encodeURIComponent(companyId)}/hand`}>
          {t("ui.LabelWorkbench.addHandRow")}
        </Link>
      </p>

      <details className="label-wb__advanced">
        <summary>{t("ui.LabelWorkbench.bulkCsv")}</summary>
        <p className="muted">{t("ui.LabelWorkbench.bulkCsvHint")}</p>
        <textarea
          value={csv}
          onChange={(e) => setCsv(e.target.value)}
          rows={4}
          className="label-wb__csv"
          data-testid="label-csv"
        />
        <button
          type="button"
          className="btn"
          disabled={!csv.trim() || busy}
          onClick={() => {
            void postLabelImportCsv(csv)
              .then((res) => {
                flash(t("ui.LabelWorkbench.imported", { n: res.created }), "good");
                return reload();
              })
              .catch((e) => flash((e as Error).message, "bad"));
          }}
        >
          {t("ui.LabelWorkbench.importDrafts")}
        </button>
      </details>
    </div>
  );
}
