import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import {
  fetchLabelCompanies,
  fetchLabelDrafts,
  postLabelDraft,
  postLabelDraftAction,
  postLabelImportCsv,
  type LabelDraft,
} from "../lib/api";
import { trackEvent } from "../lib/analytics";
import { useSourceViewer } from "../lib/SourceViewerContext";
import { withTextHighlight } from "../lib/sourceHighlight";
import { metricDisplayName, metricUnit } from "../lib/score";
import Toast from "./Toast";

const METRICS = [
  "revenue_growth_pct",
  "ebitda_margin_pct",
  "pat_growth_pct",
  "volume_growth_pct",
  "capex",
];

const PERIODS = ["FY24", "FY25", "FY26", "Q1FY26", "Q2FY26", "Q3FY26", "Q4FY26"];

type QueueCompany = {
  company_id: string;
  ticker: string;
  name: string;
  data_quality: string;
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

function formatBand(d: LabelDraft): string {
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

/** In-Desk hand-label drafts — never invent actuals; two-person accept. */
export default function LabelWorkbench({ companyId }: { companyId: string }) {
  const { openSource } = useSourceViewer();
  const [queue, setQueue] = useState<QueueCompany[]>([]);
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

  const selectedCompany = useMemo(
    () => queue.find((c) => c.company_id === form.company_id),
    [queue, form.company_id],
  );

  const filteredDrafts = useMemo(() => {
    if (statusFilter === "all") return drafts;
    return drafts.filter((d) => d.status === statusFilter);
  }, [drafts, statusFilter]);

  const reload = useCallback(async () => {
    const [q, d] = await Promise.all([
      fetchLabelCompanies(),
      fetchLabelDrafts({ companyId: form.company_id || companyId }),
    ]);
    setQueue(q.companies || []);
    setDrafts(d.drafts || []);
  }, [companyId, form.company_id]);

  useEffect(() => {
    setForm((f) => ({ ...f, company_id: companyId }));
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
        citeReady
          ? "Draft saved. You can submit it for a second reviewer."
          : "Draft saved. Add the source link and quote, then submit.",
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
          ? "Submitted for review"
          : action === "accept"
            ? "Accepted — outcome recorded"
            : "Sent back for changes",
        action === "reject" ? "info" : "good",
      );
      await reload();
    } catch (err) {
      flash((err as Error).message, "bad");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel desk-panel label-wb" data-testid="label-workbench">
      <Toast message={toast} tone={toastTone} onDismiss={() => setToast(null)} />

      <header className="label-wb__header">
        <div>
          <h2 style={{ marginTop: 0, marginBottom: 6 }}>Record a guidance outcome</h2>
          <p className="muted label-wb__lede">
            Copy the guided range and the reported result from the IR filing. A second reviewer must
            accept before it can score. Never invent actuals.
          </p>
        </div>
        <ol className="label-wb__steps" aria-label="Labeling steps">
          <li className={companyReady ? "is-done" : "is-active"}>
            <span className="label-wb__step-num">1</span>
            Company
          </li>
          <li className={numbersReady ? "is-done" : companyReady ? "is-active" : ""}>
            <span className="label-wb__step-num">2</span>
            Numbers
          </li>
          <li className={citeReady ? "is-done" : numbersReady ? "is-active" : ""}>
            <span className="label-wb__step-num">3</span>
            Source
          </li>
        </ol>
      </header>

      {queue.length > 0 && (
        <div className="label-wb__queue" data-testid="label-company-queue">
          <div className="field-label">Needs labeling</div>
          <div className="label-wb__chips" role="list">
            {queue.slice(0, 12).map((c) => (
              <button
                key={c.company_id}
                type="button"
                role="listitem"
                className={`label-wb__chip${form.company_id === c.company_id ? " is-active" : ""}`}
                onClick={() => setForm((f) => ({ ...f, company_id: c.company_id }))}
                title={c.name}
              >
                {c.ticker}
              </button>
            ))}
          </div>
        </div>
      )}

      <form className="label-wb__form" onSubmit={onCreate}>
        <section className="label-wb__section" aria-labelledby="label-wb-who">
          <h3 id="label-wb-who" className="label-wb__section-title">
            1 · Which company and period?
          </h3>
          <div className="label-wb__grid">
            <label>
              Company
              <select
                value={form.company_id}
                onChange={(e) => setForm({ ...form, company_id: e.target.value })}
                required
                data-testid="label-company-select"
              >
                {selectedCompany || !form.company_id ? null : (
                  <option value={form.company_id}>{form.company_id}</option>
                )}
                {queue.map((c) => (
                  <option key={c.company_id} value={c.company_id}>
                    {c.ticker} — {c.name}
                  </option>
                ))}
                {queue.length === 0 && form.company_id ? (
                  <option value={form.company_id}>{form.company_id}</option>
                ) : null}
              </select>
            </label>
            <label>
              Period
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
              Metric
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
        </section>

        <section className="label-wb__section" aria-labelledby="label-wb-nums">
          <h3 id="label-wb-nums" className="label-wb__section-title">
            2 · What did management guide, and what was delivered?
          </h3>
          <div className="label-wb__grid label-wb__grid--nums">
            <label>
              Guided low{unitSuffix}
              <input
                inputMode="decimal"
                value={form.guided_low}
                onChange={(e) => setForm({ ...form, guided_low: e.target.value })}
                placeholder="e.g. 5"
                data-testid="label-guided-low"
              />
            </label>
            <label>
              Guided high{unitSuffix}
              <input
                inputMode="decimal"
                value={form.guided_high}
                onChange={(e) => setForm({ ...form, guided_high: e.target.value })}
                placeholder="e.g. 8"
                data-testid="label-guided-high"
              />
            </label>
            <label>
              Actual{unitSuffix}
              <input
                inputMode="decimal"
                value={form.actual_value}
                onChange={(e) => setForm({ ...form, actual_value: e.target.value })}
                placeholder="Leave blank if period still open"
                data-testid="label-actual"
              />
            </label>
          </div>
          <label className="label-wb__full">
            Short description of the guidance (optional)
            <input
              value={form.guided_text}
              onChange={(e) => setForm({ ...form, guided_text: e.target.value })}
              placeholder="e.g. Revenue growth guidance of 5–8%"
            />
          </label>
        </section>

        <section className="label-wb__section" aria-labelledby="label-wb-cite">
          <h3 id="label-wb-cite" className="label-wb__section-title">
            3 · Cite the source
          </h3>
          <p className="muted label-wb__hint">
            Paste a short quote from the filing and the page URL. Both are required before submit.
          </p>
          <label className="label-wb__full">
            Source URL
            <input
              type="url"
              value={form.source_url}
              onChange={(e) => setForm({ ...form, source_url: e.target.value })}
              placeholder="https://…"
              data-testid="label-source-url"
            />
          </label>
          <label className="label-wb__full">
            Quote from the filing
            <textarea
              value={form.quote_span}
              onChange={(e) => setForm({ ...form, quote_span: e.target.value })}
              rows={2}
              maxLength={200}
              placeholder="Exact words from the IR page or transcript (≤200 chars)"
              data-testid="label-quote"
            />
          </label>
          <label className="label-wb__full">
            Source note (optional)
            <input
              value={form.source_ref}
              onChange={(e) => setForm({ ...form, source_ref: e.target.value })}
              placeholder="e.g. Q4FY25 results press release, p. 3"
            />
          </label>
          <ul className="label-wb__checklist" aria-label="Ready to submit checklist">
            <li className={form.source_url.trim() ? "is-ok" : ""}>
              {form.source_url.trim() ? "✓" : "○"} Source URL
            </li>
            <li className={form.quote_span.trim() ? "is-ok" : ""}>
              {form.quote_span.trim() ? "✓" : "○"} Quote
            </li>
            <li className={numbersReady ? "is-ok" : ""}>
              {numbersReady ? "✓" : "○"} Guided numbers or description
            </li>
          </ul>
        </section>

        <div className="label-wb__actions">
          <button type="submit" className="btn-primary" disabled={busy || !companyReady}>
            {busy ? "Saving…" : "Save draft"}
          </button>
          <button
            type="button"
            className="btn"
            disabled={!form.source_url}
            onClick={() =>
              openSource({
                title: `${form.period} ${metricDisplayName(form.metric)}`,
                source_url: form.source_url,
                highlight_url: withTextHighlight(form.source_url, form.quote_span),
                quote: form.quote_span,
              })
            }
          >
            Open source beside
          </button>
        </div>
      </form>

      <section className="label-wb__drafts" aria-labelledby="label-wb-drafts">
        <div className="label-wb__drafts-head">
          <h3 id="label-wb-drafts" style={{ margin: 0 }}>
            Your drafts
          </h3>
          <div className="label-wb__filters" role="group" aria-label="Filter drafts">
            {(
              [
                ["all", "All"],
                ["draft", "Drafts"],
                ["submitted", "In review"],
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
            No drafts yet for this company. Save one above.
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
                    {d.quote_span ? (
                      <p className="label-wb__draft-quote">“{d.quote_span}”</p>
                    ) : null}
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
                        Source
                      </button>
                    ) : null}
                    {d.status === "draft" && (
                      <button
                        type="button"
                        className="btn-primary"
                        disabled={!ready || busy}
                        title={ready ? "Send to a second reviewer" : "Add source URL and quote first"}
                        onClick={() => void runAction(d.id, "submit")}
                      >
                        Submit for review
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
                          Accept
                        </button>
                        <button
                          type="button"
                          className="btn-ghost"
                          disabled={busy}
                          onClick={() => void runAction(d.id, "reject")}
                        >
                          Send back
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

      <details className="label-wb__advanced">
        <summary>Bulk import from CSV</summary>
        <p className="muted">
          Paste rows with company, period, metric, guided band, actual, source URL and quote. Each
          row becomes a draft and still needs a second reviewer.
        </p>
        <textarea
          value={csv}
          onChange={(e) => setCsv(e.target.value)}
          rows={4}
          className="label-wb__csv"
          placeholder="company_id,ticker,period,metric,guided_low,guided_high,actual_value,…"
          data-testid="label-csv"
        />
        <button
          type="button"
          className="btn"
          disabled={!csv.trim() || busy}
          onClick={() => {
            void postLabelImportCsv(csv)
              .then((res) => {
                flash(`Imported ${res.created} draft(s)`, "good");
                return reload();
              })
              .catch((e) => flash((e as Error).message, "bad"));
          }}
        >
          Import as drafts
        </button>
      </details>
    </div>
  );
}
