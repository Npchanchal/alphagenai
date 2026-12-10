import { FormEvent, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import AbuseChallengeField from "../components/AbuseChallengeField";
import { METHOD_LINE_COLORS, MultiLineChart, Sparkline } from "../components/Charts";
import Disclaimer from "../components/Disclaimer";
import InfoTip from "../components/InfoTip";
import Skeleton from "../components/Skeleton";
import { useI18n } from "../i18n";
import {
  fetchAbuseChallenge,
  fetchMethodsCompare,
  postMethodFeedback,
  type MethodsCompareCatalogueItem,
  type MethodsCompareLabMethod,
  type MethodsCompareMatrix,
  type MethodsComparePayload,
  type MethodsStackCompanionCell,
  type MethodsStackReading,
} from "../lib/api";
import { useAuth } from "../lib/auth";
import { LEGAL_ENTITY } from "../lib/legal";
import { canSeeMethodsCompare } from "../lib/platformRole";
import { formatScore } from "../lib/score";

const STACK_COMPANION_COLS: Array<{
  key: keyof Pick<MethodsStackReading, "bias" | "setting" | "rev_disc" | "visibility" | "qual">;
  labelKey: string;
  titleKey: string;
  tipId: string;
}> = [
  { key: "bias", labelKey: "methods.matrix.stack.bias", titleKey: "methods.matrix.stack.biasTitle", tipId: "stack_bias" },
  { key: "setting", labelKey: "methods.matrix.stack.setting", titleKey: "methods.matrix.stack.settingTitle", tipId: "stack_setting" },
  { key: "rev_disc", labelKey: "methods.matrix.stack.revDisc", titleKey: "methods.matrix.stack.revDiscTitle", tipId: "stack_rev_disc" },
  { key: "visibility", labelKey: "methods.matrix.stack.visibility", titleKey: "methods.matrix.stack.visibilityTitle", tipId: "stack_visibility" },
  { key: "qual", labelKey: "methods.matrix.stack.qual", titleKey: "methods.matrix.stack.qualTitle", tipId: "stack_qual" },
];

function formatCompanionCell(cell: MethodsStackCompanionCell | undefined): string {
  if (!cell || cell.value == null) return "—";
  return formatScore(cell.value);
}

function StackCells({
  stack,
  t,
  rowSpan,
}: {
  stack?: MethodsStackReading;
  t: (k: string) => string;
  rowSpan: number;
}) {
  const dx = stack?.diagnosis?.ids?.length ? stack.diagnosis.ids.join(" · ") : "—";
  const flagsLabel = stack?.flags?.label || "W— · R— · D—";
  const coverage =
    stack?.coverage?.scored
      ? stack.coverage.silence || t("methods.matrix.stack.coverageScored")
      : stack?.coverage?.silence || stack?.coverage?.reason || stack?.coverage?.status || "—";
  return (
    <>
      {STACK_COMPANION_COLS.map((col) => {
        const cell = stack?.[col.key];
        return (
          <td
            key={col.key}
            rowSpan={rowSpan}
            className="num mono methods-matrix-stack-cell"
            title={cell?.sentence || t(col.titleKey)}
            data-testid={col.key === "bias" ? "methods-stack-bias" : undefined}
          >
            {formatCompanionCell(cell)}
          </td>
        );
      })}
      <td
        rowSpan={rowSpan}
        className="methods-matrix-stack-cell methods-matrix-dx"
        title={stack?.diagnosis?.patterns?.map((p) => `${p.id} ${p.label}`).join("; ") || undefined}
        data-testid="methods-stack-diagnosis"
      >
        {dx}
      </td>
      <td
        rowSpan={rowSpan}
        className="methods-matrix-stack-cell methods-matrix-flags mono"
        title={
          stack?.flags?.deduction
            ? t("methods.matrix.stack.flagsDeduction").replace("{n}", String(stack.flags.deduction))
            : t("methods.matrix.stack.flagsTitle")
        }
        data-testid="methods-stack-flags"
      >
        {flagsLabel}
      </td>
      <td
        rowSpan={rowSpan}
        className="methods-matrix-stack-cell methods-matrix-coverage"
        title={coverage}
        data-testid="methods-stack-coverage"
      >
        {coverage}
      </td>
    </>
  );
}

type Target =
  | { kind: "catalogue"; code: string; label: string }
  | { kind: "lab"; code: string; label: string };

function statusClass(status: string): string {
  if (status === "published") return "quality-badge hand_labeled";
  if (status === "retired") return "quality-badge scaffold";
  return "quality-badge listing_provisional";
}

function MethodCommentForm({
  target,
  onDone,
}: {
  target: Target;
  onDone: () => void;
}) {
  const { t } = useI18n();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [firm, setFirm] = useState("");
  const [comment, setComment] = useState("");
  const [challengeId, setChallengeId] = useState("");
  const [challengePrompt, setChallengePrompt] = useState("");
  const [challengeAnswer, setChallengeAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState(false);

  useEffect(() => {
    let cancelled = false;
    void fetchAbuseChallenge()
      .then((ch) => {
        if (cancelled) return;
        setChallengeId(ch.challenge_id);
        setChallengePrompt(ch.prompt);
      })
      .catch(() => {
        if (!cancelled) {
          setChallengeId("");
          setChallengePrompt("");
        }
      });
    return () => {
      cancelled = true;
    };
  }, [target.code, target.kind]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await postMethodFeedback({
        name,
        email,
        firm: firm || undefined,
        comment,
        method_code: target.kind === "catalogue" ? target.code : undefined,
        lab_code: target.kind === "lab" ? target.code : undefined,
        challenge_id: challengeId,
        challenge_answer: challengeAnswer,
      });
      setOk(true);
      setComment("");
      setChallengeAnswer("");
    } catch (err) {
      setError(err instanceof Error ? err.message : t("methods.form.error"));
      try {
        const ch = await fetchAbuseChallenge();
        setChallengeId(ch.challenge_id);
        setChallengePrompt(ch.prompt);
      } catch {
        /* keep prior challenge */
      }
    } finally {
      setBusy(false);
    }
  }

  if (ok) {
    return (
      <div className="pilot-form-success" data-testid="method-feedback-success">
        <p>
          <strong>{t("methods.form.thanks")}</strong> {t("methods.form.thanksBody")}
        </p>
        <button type="button" className="btn" onClick={onDone}>
          {t("methods.form.close")}
        </button>
      </div>
    );
  }

  return (
    <form className="pilot-form" onSubmit={onSubmit} data-testid="method-feedback-form">
      <p className="muted">
        {t("methods.form.about")} <strong>{target.label}</strong>
      </p>
      <label>
        {t("methods.form.name")}
        <input required value={name} onChange={(e) => setName(e.target.value)} autoComplete="name" />
      </label>
      <label>
        {t("methods.form.email")}
        <input
          required
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          autoComplete="email"
        />
      </label>
      <label>
        {t("methods.form.firm")}
        <input value={firm} onChange={(e) => setFirm(e.target.value)} autoComplete="organization" />
      </label>
      <label>
        {t("methods.form.comment")}
        <textarea
          required
          rows={4}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          maxLength={2000}
        />
      </label>
      <AbuseChallengeField
        prompt={challengePrompt}
        answer={challengeAnswer}
        onAnswerChange={setChallengeAnswer}
        id={`method-abuse-${target.kind}-${target.code}`}
        testId="method-abuse-challenge"
      />
      {error && <p className="error">{error}</p>}
      <p className="cta-line">
        <button type="submit" className="btn primary" disabled={busy}>
          {busy ? t("methods.form.sending") : t("methods.form.submit")}
        </button>{" "}
        <button type="button" className="btn-ghost" onClick={onDone}>
          {t("methods.form.cancel")}
        </button>
      </p>
    </form>
  );
}

function CatalogueCard({
  item,
  publishedId,
  open,
  onToggle,
}: {
  item: MethodsCompareCatalogueItem;
  publishedId: string;
  open: boolean;
  onToggle: () => void;
}) {
  const { t } = useI18n();
  const isPublished = item.algorithm_id === publishedId;
  return (
    <article className="panel" data-testid={`method-catalogue-${item.code}`}>
      <header className="tier-feature-head">
        <h3 style={{ marginTop: 0 }}>
          {item.label || `${item.name} (${item.version})`}
        </h3>
        <span className={statusClass(item.status)} data-testid={`method-status-${item.code}`}>
          {isPublished ? t("methods.badge.published") : item.status.replace(/_/g, " ")}
        </span>
      </header>
      {item.when_to_use ? <p className="muted">{item.when_to_use}</p> : null}
      <p>{item.summary}</p>
      <p className="muted" style={{ fontSize: 13 }}>
        <code>{item.algorithm_id}</code>
      </p>
      <button type="button" className="btn-ghost" onClick={onToggle} data-testid={`method-comment-open-${item.code}`}>
        {open ? t("methods.form.hide") : t("methods.form.commentCta")}
      </button>
      {open ? (
        <MethodCommentForm
          target={{
            kind: "catalogue",
            code: item.code,
            label: item.label || item.name,
          }}
          onDone={onToggle}
        />
      ) : null}
    </article>
  );
}

function LabCard({
  item,
  open,
  onToggle,
}: {
  item: MethodsCompareLabMethod;
  open: boolean;
  onToggle: () => void;
}) {
  const { t } = useI18n();
  return (
    <article className="panel" data-testid={`method-lab-${item.code}`}>
      <header className="tier-feature-head">
        <h3 style={{ marginTop: 0 }}>
          {item.name} ({item.version})
        </h3>
        <span className={statusClass(item.status)}>{item.status.replace(/_/g, " ")}</span>
      </header>
      <p>{item.summary}</p>
      {item.formula ? (
        <p className="muted" style={{ fontSize: 13 }}>
          {item.formula}
        </p>
      ) : null}
      {item.params && item.params.length > 0 ? (
        <ul className="about-list">
          {item.params.slice(0, 6).map((p) => (
            <li key={p.key}>
              <strong>{p.label}</strong>
              {p.help ? ` — ${p.help}` : ""}
            </li>
          ))}
        </ul>
      ) : null}
      <button type="button" className="btn-ghost" onClick={onToggle} data-testid={`lab-comment-open-${item.code}`}>
        {open ? t("methods.form.hide") : t("methods.form.commentCta")}
      </button>
      {open ? (
        <MethodCommentForm
          target={{ kind: "lab", code: item.code, label: `${item.name} (${item.version})` }}
          onDone={onToggle}
        />
      ) : null}
    </article>
  );
}

function MethodMatrix({
  matrix,
  chartCompanyId,
  onChartCompany,
}: {
  matrix: MethodsCompareMatrix;
  chartCompanyId: string;
  onChartCompany: (id: string) => void;
}) {
  const { t } = useI18n();
  const chartCompany =
    matrix.companies.find((c) => c.company_id === chartCompanyId) || matrix.companies[0] || null;
  const chartSeries = useMemo(() => {
    if (!chartCompany) return [];
    return matrix.methods.map((m, i) => ({
      id: m.code,
      name: m.label || `${m.name} (${m.version})`,
      color: METHOD_LINE_COLORS[i % METHOD_LINE_COLORS.length],
      points: matrix.years.map((year) => ({
        label: year,
        value: chartCompany.by_method[m.code]?.[year] ?? null,
      })),
    }));
  }, [chartCompany, matrix.methods, matrix.years]);

  if (matrix.companies.length === 0) {
    return <p className="muted">{t("methods.matrix.empty")}</p>;
  }

  return (
    <>
      <div className="table-scroll methods-matrix-scroll" data-testid="methods-matrix-table">
        <table className="table methods-matrix-table">
          <thead>
            <tr>
              <th>{t("methods.matrix.company")}</th>
              <th>{t("methods.matrix.method")}</th>
              {matrix.years.map((year) => (
                <th key={year} className="num methods-matrix-year">
                  {year}
                </th>
              ))}
              <th className="methods-matrix-path">{t("methods.matrix.path")}</th>
              {STACK_COMPANION_COLS.map((col) => (
                <th key={col.key} className="num methods-matrix-stack-head" title={t(col.titleKey)}>
                  <span className="methods-matrix-stack-label">
                    {t(col.labelKey)} <InfoTip termId={col.tipId} />
                  </span>
                </th>
              ))}
              <th className="methods-matrix-stack-head" title={t("methods.matrix.stack.diagnosisTitle")}>
                <span className="methods-matrix-stack-label">
                  {t("methods.matrix.stack.diagnosis")} <InfoTip termId="stack_diagnosis" />
                </span>
              </th>
              <th className="methods-matrix-stack-head" title={t("methods.matrix.stack.flagsTitle")}>
                <span className="methods-matrix-stack-label">
                  {t("methods.matrix.stack.flags")} <InfoTip termId="stack_flags" />
                </span>
              </th>
              <th className="methods-matrix-stack-head" title={t("methods.matrix.stack.coverageTitle")}>
                <span className="methods-matrix-stack-label">
                  {t("methods.matrix.stack.coverage")} <InfoTip termId="stack_coverage" />
                </span>
              </th>
            </tr>
          </thead>
          <tbody>
            {matrix.companies.map((c) =>
              matrix.methods.map((m, mi) => {
                const yearValues = matrix.years.map((year) => c.by_method[m.code]?.[year] ?? null);
                const color = METHOD_LINE_COLORS[mi % METHOD_LINE_COLORS.length];
                const selected = c.company_id === chartCompany?.company_id;
                const stackSpan = matrix.methods.length;
                return (
                  <tr
                    key={`${c.company_id}-${m.code}`}
                    className={selected ? "row-selected" : undefined}
                    data-testid={mi === 0 ? `methods-matrix-row-${c.company_id}` : undefined}
                  >
                    {mi === 0 ? (
                      <td rowSpan={stackSpan} className="methods-matrix-company">
                        <button
                          type="button"
                          className="linkish"
                          onClick={() => onChartCompany(c.company_id)}
                        >
                          <strong>{c.ticker}</strong>
                          <span className="muted methods-matrix-company-name"> · {c.name}</span>
                        </button>
                      </td>
                    ) : null}
                    <td className="methods-matrix-method-cell">
                      <span className="methods-matrix-swatch" style={{ background: color }} aria-hidden />
                      {m.name}
                      <span className="muted"> ({m.version})</span>
                      {m.family === "lab_research" ? (
                        <span className="quality-badge listing_provisional methods-matrix-lab-badge">
                          Lab research
                        </span>
                      ) : null}
                    </td>
                    {matrix.years.map((year, yi) => (
                      <td key={`${c.company_id}-${m.code}-${year}`} className="num mono">
                        {formatScore(yearValues[yi])}
                      </td>
                    ))}
                    <td className="methods-matrix-path-cell">
                      <Sparkline values={yearValues} color={color} width={96} height={28} />
                    </td>
                    {mi === 0 ? <StackCells stack={c.stack} t={t} rowSpan={stackSpan} /> : null}
                  </tr>
                );
              }),
            )}
          </tbody>
        </table>
      </div>

      <div className="panel" data-testid="methods-matrix-chart" style={{ marginTop: 16 }}>
        <div className="panel-head" style={{ alignItems: "center", gap: 12, flexWrap: "wrap" }}>
          <h3 style={{ margin: 0 }}>{t("methods.matrix.chartTitle")}</h3>
          <label className="muted" style={{ fontSize: 13 }}>
            Stock{" "}
            <select
              value={chartCompany?.company_id || ""}
              onChange={(e) => onChartCompany(e.target.value)}
              data-testid="methods-matrix-chart-company"
            >
              {matrix.companies.map((c) => (
                <option key={c.company_id} value={c.company_id}>
                  {c.ticker} — {c.name}
                </option>
              ))}
            </select>
          </label>
        </div>
        <p className="muted" style={{ marginTop: 0 }}>
          {t("methods.matrix.chartLede")}
        </p>
        <MultiLineChart
          series={chartSeries}
          ariaLabel={`GCI by method for ${chartCompany?.ticker || "selected stock"}`}
        />
      </div>
    </>
  );
}

/** Method compare: catalogue + Method Lab research rules + desk feedback. Admin / platform seats only. */
export default function MethodsComparePage() {
  const { t } = useI18n();
  const { user, loading: authLoading } = useAuth();
  const allowed = canSeeMethodsCompare(user);
  const [data, setData] = useState<MethodsComparePayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [openKey, setOpenKey] = useState<string | null>(null);
  const [chartCompanyId, setChartCompanyId] = useState("infy");

  useEffect(() => {
    if (!allowed) {
      setData(null);
      setError(null);
      return;
    }
    let cancelled = false;
    void fetchMethodsCompare()
      .then((payload) => {
        if (!cancelled) {
          setData(payload);
          const ids = payload.matrix?.companies.map((c) => c.company_id) || [];
          if (ids.length && !ids.includes(chartCompanyId)) {
            setChartCompanyId(ids.includes("infy") ? "infy" : ids[0]);
          }
        }
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : t("methods.loadError"));
      });
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [t, allowed]);

  function toggle(key: string) {
    setOpenKey((prev) => (prev === key ? null : key));
  }

  const checks = data?.lab.checks;

  if (authLoading) {
    return (
      <section className="page methods-compare-page" data-testid="methods-compare-page">
        <p className="muted">{t("methods.loading")}</p>
      </section>
    );
  }

  if (!allowed) {
    return (
      <section className="page methods-compare-page" data-testid="methods-compare-page">
        <p className="page-kicker">{LEGAL_ENTITY}</p>
        <h1>{t("methods.title")}</h1>
        <div className="panel" data-testid="methods-compare-denied">
          <p className="muted">
            Method compare and feedback is limited to organisation admins and platform admin seats.
          </p>
          <p>
            <Link to="/login" state={{ from: "/methods" }} className="btn-primary">
              Log in
            </Link>
            {" · "}
            <Link to="/methodology">{t("footer.methodology")}</Link>
            {" · "}
            <Link to="/tracker">{t("methods.openScreener")}</Link>
          </p>
        </div>
      </section>
    );
  }

  return (
    <section className="page methods-compare-page" data-testid="methods-compare-page">
      <p className="page-kicker">{LEGAL_ENTITY}</p>
      <h1>{t("methods.title")}</h1>
      <p className="lede">{t("methods.lede")}</p>
      {data?.note ? <aside className="disclaimer" role="note">{data.note}</aside> : null}

      {error && <p className="error">{error}</p>}
      {!data && !error && <Skeleton rows={6} label={t("methods.loading")} />}

      {data && (
        <>
          <div className="panel" data-testid="methods-published">
            <h2 style={{ marginTop: 0 }}>{t("methods.published.title")}</h2>
            <p>
              <strong>{data.published.method_label || data.published.algorithm_id}</strong>
              {data.published.revision ? ` · ${data.published.revision}` : ""}
            </p>
            <p className="muted">{t("methods.published.hint")}</p>
          </div>

          {data.matrix ? (
            <div className="panel" data-testid="methods-matrix">
              <h2 style={{ marginTop: 0 }}>{t("methods.matrix.title")}</h2>
              <p className="muted">{t("methods.matrix.lede")}</p>
              {data.matrix.note ? (
                <aside className="disclaimer" role="note">
                  {data.matrix.note}
                </aside>
              ) : null}
              <MethodMatrix
                matrix={data.matrix}
                chartCompanyId={chartCompanyId}
                onChartCompany={setChartCompanyId}
              />
            </div>
          ) : null}

          <h2>{t("methods.catalogue.title")}</h2>
          <p className="muted">{t("methods.catalogue.lede")}</p>
          <div className="desk-guide-grid">
            {data.catalogue.map((item) => (
              <CatalogueCard
                key={item.code}
                item={item}
                publishedId={data.published.algorithm_id}
                open={openKey === `c:${item.code}`}
                onToggle={() => toggle(`c:${item.code}`)}
              />
            ))}
          </div>

          <h2>{t("methods.lab.title")}</h2>
          <aside className="disclaimer" role="note" data-testid="methods-lab-banner">
            {t("methods.lab.banner")}
          </aside>
          <p className="muted">{t("methods.lab.lede")}</p>
          <div className="desk-guide-grid">
            {data.lab.methods.map((item) => (
              <LabCard
                key={item.code}
                item={item}
                open={openKey === `l:${item.code}`}
                onToggle={() => toggle(`l:${item.code}`)}
              />
            ))}
          </div>

          {checks && (
            <div className="panel" data-testid="methods-checks">
              <h2 style={{ marginTop: 0 }}>{t("methods.checks.title")}</h2>
              <p className="muted">{t("methods.checks.lede")}</p>
              <ul className="about-list">
                {checks.alternating_record != null && (
                  <li>
                    <strong>{t("methods.checks.alternating")}</strong> {String(checks.alternating_record)}
                  </li>
                )}
                {checks.steady_record != null && (
                  <li>
                    <strong>{t("methods.checks.steady")}</strong> {String(checks.steady_record)}
                  </li>
                )}
                {checks.low_growth_beat != null && (
                  <li>
                    <strong>{t("methods.checks.lowGrowth")}</strong> {String(checks.low_growth_beat)}
                  </li>
                )}
                {checks.one_pp_miss != null && (
                  <li>
                    <strong>{t("methods.checks.onePp")}</strong> {String(checks.one_pp_miss)}
                  </li>
                )}
              </ul>
            </div>
          )}

          <p className="cta-line">
            <Link className="btn" to={data.lab_cta || "/desk?tab=lab"}>
              {t("methods.labCta")}
            </Link>{" "}
            <Link to="/tracker">{t("methods.openScreener")}</Link>
            {" · "}
            <Link to="/desk">{t("methods.openWorkbench")}</Link>
            {" · "}
            <Link to="/labeling">{t("methods.openLabeling")}</Link>
            {" · "}
            <Link to="/methodology">{t("footer.methodology")}</Link>
            {" · "}
            <Link to="/pilot">{t("footer.pilot")}</Link>
          </p>
        </>
      )}

      <Disclaimer />
    </section>
  );
}
