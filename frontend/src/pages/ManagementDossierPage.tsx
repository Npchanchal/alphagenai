import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { BarChart, DonutChart, LineChart } from "../components/Charts";
import Disclaimer from "../components/Disclaimer";
import QualityBadge from "../components/QualityBadge";
import TierBadge from "../components/TierBadge";
import Skeleton from "../components/Skeleton";
import Toast from "../components/Toast";
import { useI18n } from "../i18n";
import { ApiError, fetchManagementDossier, type ManagementDossier } from "../lib/api";
import { formatDossierDate, formatScore, metricDisplayName, scoreClass } from "../lib/score";
import { setSeoOverride } from "../lib/seoOverride";

const SECTIONS = [
  { id: "speakers", labelKey: "mgmt.toc.speakers" },
  { id: "delivery", labelKey: "mgmt.toc.delivery" },
  { id: "companions", labelKey: "mgmt.toc.companions" },
  { id: "revisions", labelKey: "mgmt.toc.revisions" },
  { id: "metrics", labelKey: "mgmt.toc.metrics" },
  { id: "patterns", labelKey: "mgmt.toc.patterns" },
  { id: "diagnostics", labelKey: "mgmt.toc.diagnostics" },
] as const;

function paramChips(m: {
  parameters?: {
    group_weight: number;
    guidance_authority: number;
    sets_guidance: boolean;
    board_role: boolean;
    kmp: boolean;
  };
}): string[] {
  const p = m.parameters;
  if (!p) return [];
  const chips = [
    `Weight ${p.group_weight.toFixed(2)}`,
    `Authority ${p.guidance_authority.toFixed(2)}`,
  ];
  if (p.sets_guidance) chips.push("Sets guidance");
  if (p.board_role) chips.push("Board");
  if (p.kmp) chips.push("KMP");
  return chips;
}

export default function ManagementDossierPage() {
  const { id = "" } = useParams();
  const { t } = useI18n();
  const [data, setData] = useState<ManagementDossier | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setData(null);
    setError(null);
    if (!id) return;
    fetchManagementDossier(id)
      .then((body) => {
        if (!cancelled) setData(body);
      })
      .catch((err) => {
        if (cancelled) return;
        const msg =
          err instanceof ApiError ? err.message : t("mgmt.loadError");
        setError(msg);
        setToast(msg);
      });
    return () => {
      cancelled = true;
    };
  }, [id, t]);

  useEffect(() => {
    if (!data) {
      setSeoOverride(null);
      return;
    }
    const gciBit =
      data.gci != null
        ? ` · GCI ${formatScore(data.gci)}${data.confidence_tier ? ` · ${data.confidence_tier}` : ""}`
        : "";
    setSeoOverride({
      title: `${data.name} — Management dossier${gciBit} | CiteAlpha`,
      description: t("mgmt.seoDescription", { name: data.name }),
      robots: "noindex,follow",
    });
    return () => setSeoOverride(null);
  }, [data, t]);

  if (error && !data) {
    return (
      <section className="dossier-page mgmt-page" data-testid="mgmt-dossier">
        <Link className="back" to={id ? `/companies/${id}` : "/tracker"}>
          {t("mgmt.back")}
        </Link>
        <p className="muted" role="alert">
          {error}
        </p>
      </section>
    );
  }

  if (!data) {
    return (
      <section className="dossier-page mgmt-page" data-testid="mgmt-dossier">
        <Skeleton rows={8} />
      </section>
    );
  }

  const mix = data.delivery_mix;
  const charts = data.charts;
  const timelinePoints = charts.delivery_timeline.map((row) => ({
    label: row.period,
    value: row.closed ? Math.round((100 * (row.exceeded + row.met)) / row.closed) : null,
  }));
  const surpriseByPeriod = (() => {
    const map = new Map<string, number[]>();
    for (const row of charts.surprise_series) {
      const list = map.get(row.period) || [];
      list.push(row.surprise);
      map.set(row.period, list);
    }
    return Array.from(map.entries()).map(([label, vals]) => ({
      label,
      value: vals.reduce((a, b) => a + b, 0) / vals.length,
    }));
  })();
  const companionBars = charts.companion_bars
    .filter((row) => row.value != null)
    .map((row) => ({
      label: row.name,
      value: row.value as number,
      color: "var(--accent)",
    }));
  const directors = data.directors?.length ? data.directors : data.speakers;
  const group = data.directors_group;
  const memberScoreBars = (
    charts.member_scores?.length
      ? charts.member_scores
          .filter((s) => s.value != null)
          .map((s) => ({
            label: s.label,
            value: s.value as number,
            color: "var(--accent)",
          }))
      : directors
          .filter((s) => s.member_score != null)
          .map((s) => ({
            label: s.speaker,
            value: s.member_score as number,
            color: "var(--accent)",
          }))
  );
  const speakerBars = directors
    .filter((s) => s.met_or_beat_share != null)
    .map((s) => ({
      label: s.position || s.speaker,
      value: s.met_or_beat_share as number,
      color: "var(--good)",
    }));
  const metricBars = charts.metric_delivery
    .filter((m) => m.met_or_beat_share != null)
    .map((m) => ({
      label: metricDisplayName(m.parameter),
      value: m.met_or_beat_share as number,
    }));
  const rangeSlices = [
    { label: t("mgmt.chart.above"), value: charts.results_vs_range.above, color: "var(--good)" },
    { label: t("mgmt.chart.inside"), value: charts.results_vs_range.inside, color: "var(--accent)" },
    { label: t("mgmt.chart.below"), value: charts.results_vs_range.below, color: "var(--bad)" },
  ].filter((s) => s.value > 0);
  const revisionBars = [
    {
      label: t("mgmt.chart.weaker"),
      value: charts.revision_direction.toward_weaker,
      color: "var(--bad)",
    },
    {
      label: t("mgmt.chart.stronger"),
      value: charts.revision_direction.toward_stronger,
      color: "var(--good)",
    },
  ].filter((r) => r.value > 0);
  const deliverySlices = [
    { label: t("mgmt.chart.exceeded"), value: mix.exceeded, color: "var(--good)" },
    { label: t("mgmt.chart.met"), value: mix.met, color: "var(--accent)" },
    { label: t("mgmt.chart.missed"), value: mix.missed, color: "var(--bad)" },
  ].filter((s) => s.value > 0);

  const patterns = data.integrity_diagnosis?.patterns || [];
  const diagnostics = data.diagnostics;

  return (
    <section className="dossier-page mgmt-page" data-testid="mgmt-dossier">
      <Toast message={toast} onDismiss={() => setToast(null)} tone="info" />

      <Link className="back" to={`/companies/${data.company_id}`}>
        {t("mgmt.back")}
      </Link>

      <div className="dossier-hero">
        <div>
          <p className="page-kicker">{t("mgmt.kicker")}</p>
          <h1 data-testid="mgmt-title">
            {data.name}
            <span className="muted" style={{ fontWeight: 500 }}>
              {" "}
              · {t("mgmt.titleSuffix")}
            </span>
          </h1>
          <div className="dossier-meta">
            <span>
              <strong>{data.ticker}</strong> · {data.sector}
            </span>
            {data.data_quality ? <QualityBadge quality={data.data_quality} /> : null}
            {data.confidence_tier ? (
              <span>
                <TierBadge tier={data.confidence_tier} />
              </span>
            ) : null}
            {data.as_of ? (
              <span data-testid="mgmt-as-of">
                {t("dossier.asOf", { date: formatDossierDate(data.as_of) })}
              </span>
            ) : null}
          </div>
          <p className="muted" data-testid="mgmt-note">
            {data.note}
          </p>
        </div>
        <div className="dossier-score-block">
          <div className={`score-large ${scoreClass(data.gci)}`} data-testid="mgmt-gci">
            {data.gci != null ? formatScore(data.gci) : "—"}
          </div>
          <p className="muted">{t("mgmt.gciCaption")}</p>
          <p className="muted" style={{ marginTop: 8 }}>
            <Link to={`/companies/${data.company_id}`} className="inline-link">
              {t("mgmt.openDelivery")}
            </Link>
          </p>
        </div>
      </div>

      <nav className="dossier-toc" aria-label={t("mgmt.tocAria")}>
        {SECTIONS.map((s) => (
          <a key={s.id} href={`#${s.id}`} className="dossier-toc-link">
            {t(s.labelKey)}
          </a>
        ))}
      </nav>

      <div className="mgmt-grid">
        <section className="panel" id="speakers" data-testid="mgmt-speakers">
          <div className="panel-head">
            <h2>{t("mgmt.speakers.title")}</h2>
          </div>
          <p className="muted">{t("mgmt.speakers.lede")}</p>

          <div className="mgmt-group-score" data-testid="mgmt-group-score">
            <div>
              <p className="page-kicker">{t("mgmt.group.kicker")}</p>
              <div
                className={`score-large ${scoreClass(group?.group_score ?? null)}`}
                data-testid="mgmt-group-value"
              >
                {group?.group_score != null ? formatScore(group.group_score) : "—"}
              </div>
              <p className="muted">{t("mgmt.group.caption")}</p>
            </div>
            <p data-testid="mgmt-group-sentence">
              {group?.sentence || t("mgmt.group.empty")}
            </p>
          </div>

          {directors.length === 0 ? (
            <p className="muted">{t("mgmt.speakers.empty")}</p>
          ) : (
            <>
              <h3 className="mgmt-subhead">{t("mgmt.speakers.memberScores")}</h3>
              <BarChart
                rows={memberScoreBars}
                max={100}
                ariaLabel={t("mgmt.speakers.memberChartAria")}
              />
              <h3 className="mgmt-subhead">{t("mgmt.speakers.metShare")}</h3>
              <BarChart
                rows={speakerBars}
                max={100}
                unit="%"
                ariaLabel={t("mgmt.speakers.chartAria")}
              />
              <ul className="mgmt-speaker-list">
                {directors.map((s) => (
                  <li
                    key={`${s.position_id || s.position || "x"}-${s.name || s.speaker}`}
                    data-testid={`mgmt-director-${s.position_id || "other"}`}
                    className={s.attributed === false ? "mgmt-director-empty" : undefined}
                  >
                    <div className="mgmt-director-head">
                      <strong>{s.name || t("mgmt.speakers.unnamed")}</strong>
                      <span className="mgmt-position-chip">
                        {s.position_label || s.position || s.speaker}
                      </span>
                      <span
                        className={`score-inline ${scoreClass(s.member_score ?? null)}`}
                        data-testid="mgmt-member-score"
                      >
                        {s.member_score != null ? formatScore(s.member_score) : "—"}
                      </span>
                    </div>
                    <div className="mgmt-param-chips" aria-label={t("mgmt.speakers.paramsAria")}>
                      {paramChips(s).map((chip) => (
                        <span key={chip} className="mgmt-param-chip">
                          {chip}
                        </span>
                      ))}
                    </div>
                    <span className="muted">
                      {s.closed_figures} {t("mgmt.speakers.figures")}
                      {s.met_or_beat_share != null
                        ? ` · ${s.met_or_beat_share}% ${t("mgmt.speakers.metOrBeat")}`
                        : ""}
                    </span>
                    <p>{s.sentence}</p>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>

        <section className="panel" id="delivery" data-testid="mgmt-delivery">
          <div className="panel-head">
            <h2>{t("mgmt.delivery.title")}</h2>
          </div>
          <p className="muted">
            {(data.profile.results_vs_range && data.profile.results_vs_range.sentence) ||
              t("mgmt.delivery.lede")}
          </p>
          <div className="mgmt-chart-pair">
            <DonutChart
              slices={deliverySlices}
              centerLabel={String(mix.closed)}
              ariaLabel={t("mgmt.delivery.donutAria")}
            />
            <div>
              <h3 className="mgmt-subhead">{t("mgmt.delivery.vsRange")}</h3>
              <DonutChart
                slices={rangeSlices}
                ariaLabel={t("mgmt.delivery.rangeAria")}
              />
            </div>
          </div>
          <h3 className="mgmt-subhead">{t("mgmt.delivery.timeline")}</h3>
          <LineChart
            points={timelinePoints}
            yDomain={[0, 100]}
            ariaLabel={t("mgmt.delivery.timelineAria")}
          />
          <p className="muted chart-caption">{t("mgmt.delivery.timelineCaption")}</p>
        </section>

        <section className="panel" id="companions" data-testid="mgmt-companions">
          <div className="panel-head">
            <h2>{t("mgmt.companions.title")}</h2>
          </div>
          <p className="muted">{data.companions.note || t("mgmt.companions.lede")}</p>
          <BarChart
            rows={companionBars}
            max={100}
            unit=""
            ariaLabel={t("mgmt.companions.chartAria")}
          />
          <ul className="mgmt-companion-list">
            {(data.companions.indexes || []).map((ix) => (
              <li key={ix.id}>
                <strong>{ix.name}</strong>
                <span className="muted">
                  {" "}
                  · {ix.value != null ? formatScore(ix.value) : "—"}
                  {ix.rows != null ? ` · ${ix.rows} ${t("mgmt.speakers.figures")}` : ""}
                </span>
                <p className="muted">{ix.question}</p>
                <p>{ix.sentence}</p>
              </li>
            ))}
          </ul>
        </section>

        <section className="panel" id="revisions" data-testid="mgmt-revisions">
          <div className="panel-head">
            <h2>{t("mgmt.revisions.title")}</h2>
          </div>
          <p className="muted">
            {(data.profile.in_year_revisions && data.profile.in_year_revisions.sentence) ||
              t("mgmt.revisions.lede")}
          </p>
          <BarChart rows={revisionBars} ariaLabel={t("mgmt.revisions.chartAria")} />
          <h3 className="mgmt-subhead">{t("mgmt.revisions.surprise")}</h3>
          <LineChart
            points={surpriseByPeriod}
            ariaLabel={t("mgmt.revisions.surpriseAria")}
          />
          <p className="muted chart-caption">{t("mgmt.revisions.surpriseCaption")}</p>
        </section>

        <section className="panel" id="metrics" data-testid="mgmt-metrics">
          <div className="panel-head">
            <h2>{t("mgmt.metrics.title")}</h2>
          </div>
          <p className="muted">{t("mgmt.metrics.lede")}</p>
          <BarChart
            rows={metricBars}
            max={100}
            unit="%"
            ariaLabel={t("mgmt.metrics.chartAria")}
          />
          {(data.profile.divergences || []).length > 0 ? (
            <ul className="mgmt-divergence-list">
              {data.profile.divergences.map((d) => (
                <li key={`${d.period}-${d.kind}`}>
                  <strong>{d.period}</strong> — {d.sentence}
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">{t("mgmt.metrics.noDivergence")}</p>
          )}
        </section>

        <section className="panel" id="patterns" data-testid="mgmt-patterns">
          <div className="panel-head">
            <h2>{t("mgmt.patterns.title")}</h2>
          </div>
          <p className="muted">{t("mgmt.patterns.lede")}</p>
          {patterns.length === 0 ? (
            <p className="muted">{t("mgmt.patterns.empty")}</p>
          ) : (
            <ul className="mgmt-pattern-list">
              {patterns.map((p) => (
                <li key={p.id}>
                  <strong>{p.label}</strong>
                  {p.detail ? <p className="muted">{p.detail}</p> : null}
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="panel" id="diagnostics" data-testid="mgmt-diagnostics">
          <div className="panel-head">
            <h2>{t("mgmt.diagnostics.title")}</h2>
          </div>
          <p className="muted">{diagnostics?.note || t("mgmt.diagnostics.lede")}</p>
          <div className="mgmt-diag-grid">
            <DiagBlock
              title={t("mgmt.diagnostics.withdrawals")}
              count={(diagnostics?.withdrawals || []).length}
              empty={t("mgmt.diagnostics.none")}
              items={(diagnostics?.withdrawals || []).map(
                (w) => `${metricDisplayName(w.parameter)} · ${w.period}`
              )}
            />
            <DiagBlock
              title={t("mgmt.diagnostics.reinstatements")}
              count={(diagnostics?.reinstatements || []).length}
              empty={t("mgmt.diagnostics.none")}
              items={(diagnostics?.reinstatements || []).map(
                (w) =>
                  `${metricDisplayName(w.parameter)} · ${w.withdrawn} → ${w.reinstated}`
              )}
            />
            <DiagBlock
              title={t("mgmt.diagnostics.basis")}
              count={(diagnostics?.basis_switches || []).length}
              empty={t("mgmt.diagnostics.none")}
              items={(diagnostics?.basis_switches || []).map(
                (w) =>
                  `${metricDisplayName(w.parameter)} · ${w.from_basis} → ${w.to_basis}`
              )}
            />
            <DiagBlock
              title={t("mgmt.diagnostics.extensions")}
              count={(diagnostics?.deadline_extensions || []).length}
              empty={t("mgmt.diagnostics.none")}
              items={(diagnostics?.deadline_extensions || []).map(
                (w) =>
                  `${w.subject || w.commitment_id} · ${w.old_deadline} → ${w.new_deadline}`
              )}
            />
          </div>
          {diagnostics?.thin_history ? (
            <p className="muted" style={{ marginTop: 12 }}>
              {t("mgmt.diagnostics.thin", {
                periods: diagnostics.thin_history.closed_periods,
                threshold: diagnostics.thin_history.threshold,
              })}
            </p>
          ) : null}
        </section>
      </div>

      <footer className="dossier-footer">
        <Link to="/methodology" className="inline-link">
          {t("dossier.footer.methodology")}
        </Link>
        <span>·</span>
        <Link to={`/companies/${data.company_id}`} className="inline-link">
          {t("mgmt.openDelivery")}
        </Link>
        <span>·</span>
        <span>{t("dossier.footer.disclaimer")}</span>
        <Disclaimer />
      </footer>
    </section>
  );
}

function DiagBlock({
  title,
  count,
  empty,
  items,
}: {
  title: string;
  count: number;
  empty: string;
  items: string[];
}) {
  return (
    <div className="mgmt-diag-block">
      <h3 className="mgmt-subhead">
        {title} <span className="muted">({count})</span>
      </h3>
      {items.length === 0 ? (
        <p className="muted">{empty}</p>
      ) : (
        <ul>
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
