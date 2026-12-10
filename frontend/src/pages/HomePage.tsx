import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { ChangeTriple } from "../components/ChangeChip";
import Disclaimer from "../components/Disclaimer";
import InfoTip from "../components/InfoTip";
import PlanScopeNotice from "../components/PlanScopeNotice";
import PublishedCountLine from "../components/PublishedCountLine";
import QualityBadge from "../components/QualityBadge";
import TierBadge from "../components/TierBadge";
import SectorLeaderboard from "../components/SectorLeaderboard";
import Skeleton from "../components/Skeleton";
import TabBar from "../components/TabBar";
import WatchlistToggle from "../components/WatchlistToggle";
import { useAuth } from "../lib/auth";
import { canSeeMethodsCompare } from "../lib/platformRole";
import { useI18n } from "../i18n";
import {
  fetchAlerts,
  fetchCompanies,
  fetchCompaniesCount,
  fetchCoreBulk,
  fetchMarketIndexes,
  fetchMetrics,
  rateLimitRetrySeconds,
  searchCompanies,
  withRateLimitRetry,
  type AlertItem,
  type CompanySummary,
  type CoreBulkRow,
  type MarketIndex,
  type MetricCatalogRow,
} from "../lib/api";
import { useEntitlements } from "../lib/entitlements";
import { useGciMethodChoice } from "../lib/gciMethod";
import { listedIndexes, useMarketChoice } from "../lib/markets";
import { formatScore, scoreClass, formatCompanyScore, formatDossierDate, metricDisplayName } from "../lib/score";
import { severityLabel } from "../lib/severity";
import { setSeoOverride } from "../lib/seoOverride";

const GCI_DEEP = new Set(["IN"]);

function listingHitToSummary(h: {
  id: string;
  name: string;
  ticker: string;
  sector?: string;
  gci_score: number | null;
  data_quality?: string;
  exchange?: string;
  coverage_status?: string | null;
  market_id?: string;
}): CompanySummary {
  return {
    id: h.id,
    name: h.name,
    ticker: h.ticker,
    sector: h.sector || "",
    gci_score: h.gci_score,
    data_quality: h.data_quality,
    exchange: h.exchange,
    coverage_status: (h.coverage_status as CompanySummary["coverage_status"]) ?? null,
    market_id: h.market_id ?? "IN",
  };
}
const PAGE_SIZE = 100;
const COVERAGE_SENTENCES = new Set([
  "open_period",
  "filing_in_review",
  "no_quantified_guidance",
  "listed_only",
  "awaiting_review",
]);

type SortKey = "name" | "gci" | "delta" | "sector" | "tier" | "primary_metric" | "gaps";
type HomeTab = "universe" | "sectors";

function lensMetricGci(c: CompanySummary, metric: string): number | null {
  if (!metric) return c.primary_metric_gci ?? null;
  const fromMap = c.by_metric?.[metric];
  if (fromMap != null) return fromMap;
  if (c.primary_metric === metric) return c.primary_metric_gci ?? null;
  return null;
}

export default function HomePage() {
  const { t } = useI18n();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const { preferences, updatePreferences, user } = useAuth();
  const { entitlements, scoped, inPlan, marketAccess } = useEntitlements();
  const { method, isPreview, canSelect: canPreviewMethod } = useGciMethodChoice();
  const [methodOverlay, setMethodOverlay] = useState<Record<string, CoreBulkRow>>({});
  const homeTabs = useMemo(
    () =>
      [
        {
          id: "universe" as const,
          label: t("home.tab.universe"),
          title: t("home.tab.universeTitle"),
        },
        {
          id: "sectors" as const,
          label: t("home.tab.sectors"),
          title: t("home.tab.sectorsTitle"),
        },
      ] as const,
    [t],
  );
  const homeTab: HomeTab = searchParams.get("tab") === "sectors" ? "sectors" : "universe";
  const setHomeTab = (id: HomeTab) => {
    setSearchParams(
      (prev) => {
        const next = new URLSearchParams(prev);
        if (id === "universe") next.delete("tab");
        else next.set("tab", id);
        return next;
      },
      { replace: true },
    );
  };
  const [rows, setRows] = useState<CompanySummary[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [alertsFailed, setAlertsFailed] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [reloadTick, setReloadTick] = useState(0);
  const [loading, setLoading] = useState(true);
  const { markets, market, ready: marketsReady } = useMarketChoice();
  const marketName = markets.find((m) => m.id === market)?.name || market;
  const [indexes, setIndexes] = useState<MarketIndex[]>([]);
  const [index, setIndex] = useState(preferences?.default_index ?? "SENSEX");
  const [query, setQuery] = useState("");
  const entityQuery = query;
  const [entityExchange, setEntityExchange] = useState("");
  const [entityQuality, setEntityQuality] = useState("");
  const [entityCorpus, setEntityCorpus] = useState("");
  const [entityHits, setEntityHits] = useState<
    Array<{
      id: string;
      name: string;
      ticker: string;
      gci_score: number | null;
      data_quality?: string;
      corpus_status?: string;
      citeable_outcomes?: number;
      doc_count?: number;
      exchange?: string;
      sector?: string;
    }>
  >([]);
  // null = the index page. An array = exchange / quality / corpus / name search.
  const [listingHits, setListingHits] = useState<CompanySummary[] | null>(null);
  const [listingLoading, setListingLoading] = useState(false);
  const [sortKey, setSortKey] = useState<SortKey>("gci");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");
  const [sectorLens, setSectorLens] = useState(searchParams.get("sector") || "");
  const [metricLens, setMetricLens] = useState(searchParams.get("metric") || "");
  const [metricOptions, setMetricOptions] = useState<MetricCatalogRow[]>([]);
  // All companies, so a provisional score and every coverage status are on the first screen.
  // scored=1 on the URL keeps the scored-only list.
  const [scoredOnly, setScoredOnly] = useState(searchParams.get("scored") === "1");
  const deep = GCI_DEEP.has(market) && index === "SENSEX";
  const showLeaderboard = GCI_DEEP.has(market);
  const viewRows = useMemo(() => {
    if (!isPreview || !Object.keys(methodOverlay).length) return rows;
    return rows.map((r) => {
      const o = methodOverlay[r.id];
      if (!o || o.headline_gci == null) return r;
      return {
        ...r,
        gci_score: o.headline_gci,
        confidence_tier: (o.confidence_tier as CompanySummary["confidence_tier"]) ?? r.confidence_tier,
        algorithm_id: o.algorithm_id ?? r.algorithm_id,
        // Preview levels are not citeable PIT — hide Δ chips.
        series_kind: null,
        gci_change_pct: null,
        wow_pct: null,
        mom_pct: null,
        qoq_pct: null,
        yoy_pct: null,
      };
    });
  }, [rows, methodOverlay, isPreview]);

  const unscoredCount = useMemo(
    () => viewRows.filter((c) => c.gci_score == null).length,
    [viewRows],
  );
  const packed = useMemo(
    () =>
      (searchParams.get("packed") || "")
        .split(",")
        .map((id) => id.trim().toLowerCase())
        .filter(Boolean),
    [searchParams],
  );
  const indexName = indexes.find((ix) => ix.id === index)?.name || index;
  const scoredCount = viewRows.length - unscoredCount;
  const sectorOptions = useMemo(() => {
    const set = new Set(viewRows.map((c) => c.sector).filter(Boolean));
    return [...set].sort((a, b) => a.localeCompare(b));
  }, [viewRows]);

  useEffect(() => {
    let cancelled = false;
    void fetchMetrics(sectorLens || undefined)
      .then((body) => {
        if (cancelled) return;
        setMetricOptions(body.metrics || []);
      })
      .catch(() => {
        if (!cancelled) setMetricOptions([]);
      });
    return () => {
      cancelled = true;
    };
  }, [sectorLens]);

  useEffect(() => {
    if (!metricLens) return;
    if (metricOptions.some((m) => m.id === metricLens)) return;
    setMetricLens("");
  }, [metricOptions, metricLens]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    let list = listingHits ?? viewRows;
    if (packed.length > 0) {
      list = list.filter((c) => packed.includes(c.id.toLowerCase()));
    }
    // Quality and exchange facets filter the universe table (not only typeahead).
    if (entityQuality === "not_scored") {
      list = list.filter((c) => c.gci_score == null);
    } else if (entityQuality === "hand_labeled" || entityQuality === "demo_structured") {
      list = list.filter((c) => c.data_quality === entityQuality);
    } else if (scoredOnly) {
      list = list.filter((c) => c.gci_score != null);
    }
    if (market === "IN" && entityExchange) {
      const want = entityExchange.toUpperCase();
      list = list.filter((c) => {
        const ex = (c.exchange || "").toUpperCase();
        return ex === want || ex.includes(want);
      });
    }
    if (sectorLens) {
      list = list.filter((c) => c.sector === sectorLens);
    }
    if (q) {
      list = list.filter(
        (c) =>
          c.name.toLowerCase().includes(q) ||
          c.ticker.toLowerCase().includes(q) ||
          c.sector.toLowerCase().includes(q)
      );
    }
    const dir = sortDir === "asc" ? 1 : -1;
    const TIER_RANK: Record<string, number> = { deep: 3, established: 2, provisional: 1 };
    const effectiveSort: SortKey = metricLens && sortKey === "gci" ? "primary_metric" : sortKey;
    return [...list].sort((a, b) => {
      // Unscored rows go last whatever the sort direction.
      const aUn = a.gci_score == null;
      const bUn = b.gci_score == null;
      if (aUn !== bUn) return aUn ? 1 : -1;
      const na = (v: number | null | undefined) =>
        v == null || Number.isNaN(v) ? -Infinity * dir : v;
      switch (effectiveSort) {
        case "name":
          return a.name.localeCompare(b.name) * dir;
        case "sector":
          return a.sector.localeCompare(b.sector) * dir;
        case "delta":
          return (na(a.gci_change_pct) - na(b.gci_change_pct)) * dir;
        case "tier": {
          const ta = TIER_RANK[a.confidence_tier ?? ""] ?? 0;
          const tb = TIER_RANK[b.confidence_tier ?? ""] ?? 0;
          if (ta !== tb) return (ta - tb) * dir;
          return ((a.closed_periods ?? 0) - (b.closed_periods ?? 0)) * dir;
        }
        case "primary_metric": {
          const am = lensMetricGci(a, metricLens);
          const bm = lensMetricGci(b, metricLens);
          const aMiss = am == null;
          const bMiss = bm == null;
          if (aMiss !== bMiss) return aMiss ? 1 : -1;
          return (na(am) - na(bm)) * dir;
        }
        case "gaps":
          return ((a.metric_gap_count ?? 0) - (b.metric_gap_count ?? 0)) * dir;
        case "gci":
        default:
          return (na(a.gci_score) - na(b.gci_score)) * dir;
      }
    });
  }, [viewRows, listingHits, query, sortKey, sortDir, scoredOnly, packed, sectorLens, metricLens, entityQuality, entityExchange, market]);

  useEffect(() => {
    if (!isPreview || !canPreviewMethod || method === "classic") {
      setMethodOverlay({});
      return;
    }
    const ids = rows
      .filter((c) => c.gci_score != null || c.data_quality === "hand_labeled")
      .map((c) => c.id)
      .slice(0, 100);
    if (!ids.length) {
      setMethodOverlay({});
      return;
    }
    let cancelled = false;
    void fetchCoreBulk({ company_ids: ids, ruleset: method })
      .then((body) => {
        if (cancelled) return;
        const next: Record<string, CoreBulkRow> = {};
        for (const row of body.rows || []) {
          next[row.company_id] = row;
        }
        setMethodOverlay(next);
      })
      .catch(() => {
        if (!cancelled) setMethodOverlay({});
      });
    return () => {
      cancelled = true;
    };
  }, [isPreview, canPreviewMethod, method, rows]);

  useEffect(() => {
    setSeoOverride({
      path: "/tracker",
      title: `GCI Screener: ${indexName} Guidance Credibility Scores — GCI by CiteAlpha`,
    });
    return () => setSeoOverride(null);
  }, [indexName]);

  function toggleSort(key: SortKey) {
    if (sortKey === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir(key === "name" || key === "sector" ? "asc" : "desc");
    }
  }

  function openCompany(c: CompanySummary) {
    navigate(`/companies/${c.id}`);
  }

  useEffect(() => {
    if (preferences?.default_index) setIndex(preferences.default_index);
  }, [preferences?.default_index]);

  useEffect(() => {
    if (market === "IN") return;
    setEntityExchange("");
    setEntityCorpus("");
  }, [market]);

  useEffect(() => {
    if (!marketsReady) return;
    let cancelled = false;
    withRateLimitRetry(() => fetchMarketIndexes(market))
      .then((r) => {
        if (cancelled) return;
        const rows = listedIndexes(r.indexes);
        setIndexes(rows);
        if (!rows.some((i) => i.id === index) && rows[0]) {
          setIndex(rows[0].id);
        }
      })
      .catch(() => undefined);
    setPage(0);
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [market, marketsReady]);

  // Hold the table until the index belongs to the market on screen, so a market
  // switch never paints one market's list under another's name.
  const indexReady = indexes.some((ix) => ix.id === index && ix.market_id === market);

  useEffect(() => {
    if (!indexReady) return;
    let cancelled = false;
    let retryTimer: number | undefined;
    setError(null);
    setLoading(true);
    const offset = page * PAGE_SIZE;
    Promise.allSettled([
      Promise.all([
        fetchCompanies({ market, index, limit: PAGE_SIZE, offset }),
        fetchCompaniesCount({ market, index }),
      ]),
      fetchAlerts(market),
    ]).then(([universe, a]) => {
      if (cancelled) return;
      if (universe.status === "fulfilled") {
        const [c, count] = universe.value;
        setRows(c);
        setTotal(count.count);
      } else {
        setError((universe.reason as Error)?.message || t("ui.HomePage.loadError"));
        const secs = rateLimitRetrySeconds(universe.reason);
        if (secs != null) {
          retryTimer = window.setTimeout(() => setReloadTick((n) => n + 1), secs * 1000);
        }
      }
      if (a.status === "fulfilled") {
        setAlerts(a.value.slice(0, 8));
        setAlertsFailed(false);
      } else {
        setAlertsFailed(true);
      }
      setLoading(false);
    });
    return () => {
      cancelled = true;
      if (retryTimer) window.clearTimeout(retryTimer);
    };
  }, [market, index, indexReady, page, reloadTick]);

  useEffect(() => {
    const q = entityQuery.trim();
    const faceted = Boolean(entityExchange || entityQuality || entityCorpus);
    // Name and facet search covers the NSE/BSE listing. Other countries use the
    // index table, which already follows the header market.
    if (market !== "IN" || (q.length < 2 && !faceted)) {
      setEntityHits([]);
      setListingHits(null);
      setListingLoading(false);
      return;
    }
    setListingLoading(true);
    let cancelled = false;
    const handle = window.setTimeout(() => {
      searchCompanies(q, 50, {
        exchange: (market === "IN" && entityExchange) || undefined,
        data_quality: entityQuality || undefined,
        corpus_status: entityCorpus || undefined,
      })
        .then((r) => {
          if (cancelled) return;
          const results = r.results || [];
          setEntityHits(q.length >= 2 ? results : []);
          setListingHits(results.map(listingHitToSummary));
        })
        .catch(() => {
          if (cancelled) return;
          setEntityHits([]);
          setListingHits([]);
        })
        .finally(() => {
          if (!cancelled) setListingLoading(false);
        });
    }, 220);
    return () => {
      cancelled = true;
      window.clearTimeout(handle);
    };
  }, [entityQuery, entityExchange, entityQuality, entityCorpus, market]);

  function setScored(next: boolean) {
    setScoredOnly(next);
    setSearchParams(
      (prev) => {
        const params = new URLSearchParams(prev);
        params.set("scored", next ? "1" : "0");
        return params;
      },
      { replace: true },
    );
  }

  function onIndexChange(ix: string) {
    setIndex(ix);
    setPage(0);
    void updatePreferences({ default_index: ix });
  }

  const pageCount = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const sortMark = (key: SortKey) =>
    sortKey === key ? (sortDir === "asc" ? " ↑" : " ↓") : "";

  return (
    <section className="screener-page">
      <p className="page-kicker" data-testid="screener-kicker">
        {!loading && total > 0 && total <= PAGE_SIZE
          ? t("screener.kicker", { index: indexName, scored: scoredCount, total })
          : `${indexName}${total > 0 ? ` · ${t("home.names", { n: total })}` : ""}`}
      </p>
      <h1>
        {t("home.title")} <InfoTip termId="tracker" />
      </h1>
      {searchParams.get("ir") === "unnamed" && (
        <p className="muted" data-testid="ir-unnamed">
          Your desk admin has not named a company for packs yet.
        </p>
      )}
      {packed.length > 0 && (
        <p className="muted" data-testid="ir-packed">
          The companies this seat may pack. <Link to="/tracker">Show the full index</Link>
        </p>
      )}
      <PublishedCountLine />
      <p className="muted screener-lede-short">{t("screener.ledeShort")}</p>
      <p className="muted lede screener-lede">
        {t("home.lede")} <InfoTip termId="gci" /> {t("ui.HomePage.prefer")}{" "}
        <strong>{t("ui.HomePage.citeable")}</strong> {t("ui.HomePage.preferTail")}{" "}
        <InfoTip termId="corpus_status" />
      </p>
      {canSeeMethodsCompare(user) && (
        <p className="muted" data-testid="screener-methods-link">
          <Link to="/methods">{t("methods.surfaceLink")}</Link>
        </p>
      )}

      <div className="universe-filters" data-testid="universe-filters">
        <p className="muted" data-testid="market-static" style={{ margin: 0, alignSelf: "end" }}>
          {t("common.market")}: <strong>{marketName || "India"}</strong>
        </p>
        <div className="index-chips" role="group" aria-label={t("common.index")}>
          {(indexes.length ? indexes : [{ id: index, name: index }]).map((ix) => (
            <button
              key={ix.id}
              type="button"
              className={ix.id === index ? "chip active" : "chip"}
              onClick={() => onIndexChange(ix.id)}
              data-testid={`index-chip-${ix.id}`}
            >
              {ix.name}
            </button>
          ))}
        </div>
        <label className="universe-search entity-search" data-testid="entity-search">
          {t("ui.HomePage.search")} <InfoTip termId="corpus_status" />
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={t("home.searchPlaceholder")}
            data-testid="universe-search"
            autoComplete="off"
          />
          <div className="entity-facets" data-testid="entity-facets">
            <select
              value={entityQuality}
              onChange={(e) => {
                const next = e.target.value;
                setEntityQuality(next);
                if (next === "not_scored") setScored(false);
                else if (next === "hand_labeled" || next === "demo_structured") setScored(false);
              }}
              aria-label={t("ui.HomePage.qualityFacet")}
              data-testid="quality-facet"
            >
              <option value="">{t("ui.HomePage.allQuality")}</option>
              <option value="hand_labeled">{t("ui.HomePage.handLabeled")}</option>
              <option value="demo_structured">{t("ui.HomePage.demo")}</option>
              <option value="not_scored">{t("ui.HomePage.notScored")}</option>
            </select>
            {market === "IN" && (
              <>
              <select
                value={entityExchange}
                onChange={(e) => setEntityExchange(e.target.value)}
                aria-label={t("ui.HomePage.exchangeFacet")}
                data-testid="exchange-facet"
              >
                <option value="">{t("ui.HomePage.allExchanges")}</option>
                <option value="NSE">NSE</option>
                <option value="BSE">BSE</option>
              </select>
            <select
              value={entityCorpus}
              onChange={(e) => setEntityCorpus(e.target.value)}
              aria-label={t("ui.HomePage.corpusFacet")}
              title={t("ui.HomePage.searchFacetHint")}
              data-testid="corpus-facet"
            >
              <option value="">{t("ui.HomePage.allCorpus")}</option>
              <option value="gci_citeable">{t("ui.HomePage.citeableOpt")}</option>
              <option value="gci_available">{t("ui.HomePage.inCorpus")}</option>
              <option value="listed_not_in_corpus">{t("ui.HomePage.listedOnly")}</option>
            </select>
              </>
            )}
          </div>
          {entityHits.length > 0 && (
            <ul className="entity-search-results" data-testid="entity-search-results">
              {entityHits.map((h) => (
                <li key={h.id}>
                  <button
                    type="button"
                    onClick={() => navigate(`/companies/${h.id}`)}
                  >
                    <strong>{h.ticker}</strong> {h.name}{" "}
                    <span className={`score ${scoreClass(h.gci_score)}`}>
                      {formatScore(h.gci_score)}
                    </span>
                    <span className="muted" style={{ fontSize: 11, marginLeft: 6 }}>
                      {h.exchange ? `${h.exchange} · ` : ""}
                      {h.corpus_status === "gci_citeable"
                        ? t("ui.HomePage.citeable")
                        : h.corpus_status === "listed_not_in_corpus"
                          ? t("ui.HomePage.listedNotInCorpus")
                          : h.data_quality || ""}
                      {h.doc_count != null ? ` · ${t("ui.HomePage.docs", { n: h.doc_count })}` : ""}
                      {h.citeable_outcomes != null && h.citeable_outcomes > 0
                        ? ` · ${t("ui.HomePage.citeableCount", { n: h.citeable_outcomes })}`
                        : ""}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </label>
      </div>

      {scoped && marketAccess(market) !== "all" && (
        <PlanScopeNotice
          subject={
            marketAccess(market) === "none"
              ? marketName
              : t("scope.partSubject", {
                  market: marketName,
                  held: (entitlements.coverage?.exchanges[market] || []).join(" and "),
                })
          }
        />
      )}

      {!deep && (
        <p className="scaffold-banner" data-testid="scaffold-banner">
          {market !== "IN" ? (
            t("home.marketListed", { index: indexName })
          ) : index === "NSE_ALL" || index === "BSE_ALL" || index === "IN1000" ? (
            <>
              {t("ui.HomePage.fullMasters")} <InfoTip termId="nse_bse" />
            </>
          ) : (
            t("home.scaffold")
          )}
        </p>
      )}

      <TabBar
        tabs={homeTabs}
        active={homeTab}
        onChange={(id) => setHomeTab(id as HomeTab)}
        ariaLabel={t("home.gciViews")}
      />

      {homeTab === "sectors" ? (
        <div className="workbench" data-testid="gci-sectors-tab">
          <div className="workbench-main">
            {showLeaderboard ? (
              <SectorLeaderboard market={market} index={index} limit={40} />
            ) : (
              <div className="panel">
                <p className="muted">{t("home.sectorsIndiaOnly")}</p>
              </div>
            )}
            <Disclaimer />
          </div>
        </div>
      ) : (
      <div className="workbench">
        <div className="workbench-main">
          <div className="panel">
            <div className="panel-head">
              <h2>{t("home.universe")}</h2>
              <span className="muted" style={{ fontSize: 13 }}>
                {loading || listingLoading
                  ? t("common.loading")
                  : listingHits
                    ? t("home.names", { n: filtered.length })
                    : total > 0
                      ? `${t("home.names", { n: total })} · ${page + 1}/${pageCount}`
                      : "—"}
              </span>
            </div>
            {error && <p className="error">{error}</p>}
            {(loading || listingLoading) && !error && (
              <Skeleton rows={8} label={t("common.loading")} />
            )}
            {!loading && !error && rows.length > 0 && (
              <div className="screener-scope" data-testid="screener-scope">
                <div className="index-chips" role="group" aria-label="Scored names">
                  <button
                    type="button"
                    className={scoredOnly ? "chip active" : "chip"}
                    aria-pressed={scoredOnly}
                    data-testid="scored-only-toggle"
                    onClick={() => setScored(true)}
                  >
                    {t("screener.filter.scored")} ({scoredCount})
                  </button>
                  <button
                    type="button"
                    className={!scoredOnly ? "chip active" : "chip"}
                    aria-pressed={!scoredOnly}
                    data-testid="scored-all-toggle"
                    onClick={() => setScored(false)}
                  >
                    {t("screener.filter.all")} ({rows.length})
                  </button>
                </div>
                <div className="entity-facets" data-testid="metric-lens" style={{ marginTop: 8 }}>
                  <select
                    value={sectorLens}
                    onChange={(e) => {
                      setSectorLens(e.target.value);
                      setMetricLens("");
                    }}
                    aria-label="Sector lens"
                    data-testid="sector-lens"
                  >
                    <option value="">All sectors</option>
                    {sectorOptions.map((s) => (
                      <option key={s} value={s}>
                        {s}
                      </option>
                    ))}
                  </select>
                  <select
                    value={metricLens}
                    onChange={(e) => {
                      setMetricLens(e.target.value);
                      if (e.target.value) setSortKey("primary_metric");
                    }}
                    aria-label="Metric lens"
                    data-testid="metric-lens-select"
                  >
                    <option value="">Primary metric (auto)</option>
                    {metricOptions.map((m) => (
                      <option key={m.id} value={m.id}>
                        {m.display_name || m.id}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            )}
            {!loading && !listingLoading && !error && filtered.length === 0 && (
              <div className="empty">
                {listingHits
                  ? t("home.noListingMatches")
                  : query
                    ? t("home.noSearchResults", { query })
                    : scoredOnly && rows.length > 0
                      ? t("screener.filter.noneScored")
                      : t("home.noCompanies")}
              </div>
            )}
            {!loading && !listingLoading && filtered.length > 0 && (
              <div className="table-scroll table-scroll-tall">
                <table className="table" data-testid="company-table">
                  <thead>
                    <tr>
                      <th aria-label={t("ui.HomePage.watchlist")} />
                      <th>
                        <button type="button" className="th-sort" onClick={() => toggleSort("name")}>
                          {t("common.company")}
                          {sortMark("name")}
                        </button>
                      </th>
                      <th>{t("common.ticker")}</th>
                      <th>
                        <button
                          type="button"
                          className="th-sort"
                          onClick={() => toggleSort("sector")}
                        >
                          {t("common.sector")}
                          {sortMark("sector")}
                        </button>
                      </th>
                      <th>
                        <button type="button" className="th-sort" onClick={() => toggleSort("gci")}>
                          GCI
                          {sortMark("gci")}
                        </button>{" "}
                        <InfoTip termId="gci" />
                      </th>
                      <th>
                        <button
                          type="button"
                          className="th-sort"
                          onClick={() => toggleSort("primary_metric")}
                        >
                          {metricLens
                            ? metricDisplayName(metricLens)
                            : "Primary metric"}
                          {sortMark("primary_metric")}
                        </button>
                      </th>
                      <th>
                        <button type="button" className="th-sort" onClick={() => toggleSort("gaps")}>
                          Gaps
                          {sortMark("gaps")}
                        </button>
                      </th>
                      <th>
                        <button
                          type="button"
                          className="th-sort"
                          onClick={() => toggleSort("delta")}
                        >
                          Δ GCI
                          {sortMark("delta")}
                        </button>{" "}
                        <InfoTip termId="change_trend" />
                      </th>
                      <th>
                        {t("common.quality")} <InfoTip termId="data_quality" />
                      </th>
                      <th>
                        <button type="button" className="th-sort" onClick={() => toggleSort("tier")}>
                          {t("common.confidence")}
                          {sortMark("tier")}
                        </button>
                      </th>
                      <th className="num">{t("screener.th.closed")}</th>
                      <th>{t("screener.th.lastFiling")}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map((c) => {
                      return (
                        <tr
                          key={c.id}
                          className="row-link"
                          tabIndex={0}
                          onClick={() => openCompany(c)}
                          onKeyDown={(e) => {
                            if (e.key === "Enter" || e.key === " ") {
                              e.preventDefault();
                              openCompany(c);
                            }
                          }}
                          aria-label={t("ui.HomePage.openDossier", { name: c.name })}
                        >
                          <td onClick={(e) => e.stopPropagation()}>
                            <WatchlistToggle companyId={c.id} compact />
                          </td>
                          <td>
                            <Link
                              to={`/companies/${c.id}`}
                              data-testid={`company-link-${c.id}`}
                              onClick={(e) => e.stopPropagation()}
                            >
                              {c.name}
                            </Link>
                          </td>
                          <td className="mono">
                            {c.ticker}
                            {scoped && !inPlan(c) && (
                              <span className="muted" data-testid={`outside-plan-${c.id}`}>
                                {" "}
                                · {t("scope.outsidePlan")}
                              </span>
                            )}
                          </td>
                          <td>{c.sector}</td>
                          <td
                            className={`score ${scoreClass(c.gci_score)}${
                              c.gci_score == null ? " score-reason" : ""
                            }`}
                            title={
                              c.gci_score == null
                                ? t(
                                    c.coverage_status
                                      ? `coverage.tip.${c.coverage_status}`
                                      : "screener.notScored.tip",
                                  )
                                : undefined
                            }
                            data-testid={c.gci_score == null ? `not-scored-${c.id}` : undefined}
                          >
                            {c.gci_score == null
                              ? t(
                                  COVERAGE_SENTENCES.has(c.coverage_status || "")
                                    ? `screener.coverage.${c.coverage_status}`
                                    : "screener.coverage.default",
                                )
                              : (
                                  <>
                                    {formatCompanyScore(c.gci_score, 1)}
                                    {c.confidence_tier === "provisional" ? (
                                      <span className="muted"> · {t("tier.provisional")}</span>
                                    ) : null}
                                  </>
                                )}
                          </td>
                          <td
                            className="num"
                            data-testid={`primary-metric-${c.id}`}
                            title={
                              metricLens
                                ? metricDisplayName(metricLens)
                                : c.primary_metric
                                  ? metricDisplayName(c.primary_metric)
                                  : undefined
                            }
                          >
                            {(() => {
                              const gci = lensMetricGci(c, metricLens);
                              return gci == null ? "—" : formatCompanyScore(gci, 1);
                            })()}
                          </td>
                          <td className="num" data-testid={`metric-gaps-${c.id}`}>
                            {c.gci_score == null ? "—" : (c.metric_gap_count ?? 0)}
                          </td>
                          <td>
                            <ChangeTriple
                              wow={
                                c.series_kind === "citeable_pit" && c.confidence_tier !== "provisional"
                                  ? c.wow_pct
                                  : null
                              }
                              mom={
                                c.series_kind === "citeable_pit" && c.confidence_tier !== "provisional"
                                  ? c.mom_pct
                                  : null
                              }
                              qoq={
                                c.series_kind === "citeable_pit" && c.confidence_tier !== "provisional"
                                  ? c.qoq_pct
                                  : null
                              }
                              yoy={
                                c.series_kind === "citeable_pit" && c.confidence_tier !== "provisional"
                                  ? c.yoy_pct
                                  : null
                              }
                              pop={
                                c.series_kind === "citeable_pit" && c.confidence_tier !== "provisional"
                                  ? c.gci_change_pct
                                  : null
                              }
                              popHorizon={
                                c.series_kind === "citeable_pit" && c.confidence_tier !== "provisional"
                                  ? c.gci_change_horizon
                                  : null
                              }
                            />
                          </td>
                          <td>
                            {c.gci_score == null ? (
                              <span className="muted">—</span>
                            ) : (
                              <QualityBadge
                                quality={c.data_quality}
                                testId={`quality-${c.id}`}
                              />
                            )}
                          </td>
                          <td>
                            {c.gci_score == null ? (
                              <span className="muted" data-testid={`tier-${c.id}`}>
                                {t(
                                  COVERAGE_SENTENCES.has(c.coverage_status || "")
                                    ? `screener.coverage.${c.coverage_status}`
                                    : "screener.coverage.default",
                                )}
                              </span>
                            ) : c.confidence_tier ? (
                              <span title={t("tier.depth", { periods: c.closed_periods ?? 0, metrics: c.metrics_scored ?? 0 })}>
                                <TierBadge tier={c.confidence_tier} testId={`tier-${c.id}`} />
                              </span>
                            ) : (
                              "—"
                            )}
                          </td>
                          <td className="num">{c.closed_periods ?? "—"}</td>
                          <td className="mono">{c.as_of ? formatDossierDate(c.as_of) : "—"}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
            {listingHits == null && total > PAGE_SIZE && (
              <div className="pager" data-testid="universe-pager">
                <button
                  type="button"
                  className="btn-ghost"
                  disabled={page <= 0}
                  onClick={() => setPage((p) => Math.max(0, p - 1))}
                >
                  {t("ui.HomePage.prev")}
                </button>
                <span className="muted" style={{ fontSize: 13 }}>
                  {t("ui.HomePage.range", {
                    from: page * PAGE_SIZE + 1,
                    to: Math.min((page + 1) * PAGE_SIZE, total),
                    total,
                  })}
                </span>
                <button
                  type="button"
                  className="btn-ghost"
                  disabled={page >= pageCount - 1}
                  onClick={() => setPage((p) => Math.min(pageCount - 1, p + 1))}
                >
                  {t("ui.HomePage.next")}
                </button>
              </div>
            )}
            <Disclaimer />
          </div>
        </div>

        <aside className="workbench-rail">
          <div className="panel" data-testid="alerts-panel">
            <div className="panel-head">
              <h2>
                {t("common.alerts")} <InfoTip termId="alerts" />
              </h2>
              {user && user.kind !== "guest" && (
                <Link to="/account#delivery" data-testid="delivery-alerts-link">
                  {t("ui.DeliveryAlerts.railLink")}
                </Link>
              )}
            </div>
            {loading && alerts.length === 0 ? (
              <Skeleton rows={4} />
            ) : alerts.length === 0 ? (
              <p className="muted">
                {alertsFailed ? t("common.alertsUnavailable") : t("common.noAlerts")}
              </p>
            ) : (
              <ul className="alert-list">
                {alerts.map((a) => (
                  <li
                    key={`${a.company_id}-${a.kind}-${a.message}`}
                    className={`alert-item severity-${a.severity}`}
                  >
                    <Link
                      to={
                        a.kind === "docs_pending_review"
                          ? `/desk?tab=review`
                          : `/companies/${a.company_id}`
                      }
                    >
                      <span className="alert-kind">{a.kind.replace(/_/g, " ")}</span>
                      <strong>{a.ticker}</strong> — {a.message}
                    </Link>
                    <span className={`pill ${a.severity}`}>{severityLabel(a.severity)}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </aside>
      </div>
      )}
    </section>
  );
}
