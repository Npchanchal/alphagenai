import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Disclaimer from "../components/Disclaimer";
import { NAV_ENTRIES } from "../components/NavMenu";
import { useI18n } from "../i18n";

type StatusPayload = {
  ok: boolean;
  api: string;
  index_file?: { name?: string; sha256?: string } | null;
};

type Probe = {
  id: string;
  label: string;
  detail: string;
  ok: boolean | null;
};

function indexFileDate(name?: string): string | null {
  const match = name?.match(/(20\d{2})(\d{2})(\d{2})/);
  if (!match) return null;
  const date = new Date(Date.UTC(Number(match[1]), Number(match[2]) - 1, Number(match[3])));
  return date.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

function navIncludesGril(): boolean {
  return NAV_ENTRIES.some(
    (entry) =>
      entry.kind === "group" &&
      entry.children.some((child) => child.to === "/org/gril"),
  );
}

async function probePath(path: string): Promise<{ status: number; ok: boolean }> {
  const r = await fetch(path, { method: "GET", credentials: "same-origin" });
  return { status: r.status, ok: r.status === 200 };
}

export default function StatusPage() {
  const { t } = useI18n();
  const [data, setData] = useState<StatusPayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [checks, setChecks] = useState<Probe[]>([]);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      try {
        const r = await fetch("/api/status");
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        const body = (await r.json()) as StatusPayload;
        if (!cancelled) setData(body);
      } catch (e) {
        if (!cancelled) setError(e instanceof Error ? e.message : t("common.error"));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [t]);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const pending: Probe[] = [
        { id: "health", label: "/health", detail: "…", ok: null },
        { id: "meta", label: "/api/meta", detail: "…", ok: null },
        { id: "gril", label: "/org/gril", detail: "…", ok: null },
        {
          id: "bundle",
          label: t("status.check.bundle"),
          detail: "…",
          ok: null,
        },
      ];
      if (!cancelled) setChecks(pending);

      const [health, meta, gril] = await Promise.all([
        probePath("/health").catch(() => ({ status: 0, ok: false })),
        probePath("/api/meta").catch(() => ({ status: 0, ok: false })),
        probePath("/org/gril").catch(() => ({ status: 0, ok: false })),
      ]);
      const inNav = navIncludesGril();

      if (cancelled) return;
      setChecks([
        {
          id: "health",
          label: "/health",
          detail: health.status ? String(health.status) : t("status.check.unreachable"),
          ok: health.ok,
        },
        {
          id: "meta",
          label: "/api/meta",
          detail: meta.status ? String(meta.status) : t("status.check.unreachable"),
          ok: meta.ok,
        },
        {
          id: "gril",
          label: "/org/gril",
          detail: gril.status ? String(gril.status) : t("status.check.unreachable"),
          ok: gril.ok,
        },
        {
          id: "bundle",
          label: t("status.check.bundle"),
          detail: inNav ? t("status.check.bundle_ok") : t("status.check.bundle_missing"),
          ok: inNav,
        },
      ]);
    })();
    return () => {
      cancelled = true;
    };
  }, [t]);

  return (
    <section className="help-page" data-testid="status-page">
      <p className="page-kicker">{t("status.kicker")}</p>
      <h1>{t("status.title")}</h1>
      <p className="muted lede">{t("status.lede")}</p>
      {error && <p className="error">{error}</p>}
      {data && (
        <div className="panel">
          <ul className="about-list">
            <li>
              API: <strong>{data.ok ? "up" : "down"}</strong> ({data.api})
            </li>
            <li>
              Index file date:{" "}
              <strong>{indexFileDate(data.index_file?.name) || "—"}</strong>
            </li>
          </ul>
        </div>
      )}

      <div className="panel" data-testid="status-checks" style={{ marginTop: 16 }}>
        <h2 style={{ marginTop: 0 }}>{t("status.checks_title")}</h2>
        <p className="muted" style={{ marginTop: 0 }}>
          {t("status.checks_lede")}
        </p>
        <ul className="about-list">
          {checks.map((c) => (
            <li key={c.id} data-testid={`status-check-${c.id}`}>
              {c.id === "gril" ? (
                <Link to="/org/gril">{c.label}</Link>
              ) : (
                <span>{c.label}</span>
              )}
              {": "}
              <strong>
                {c.ok == null ? "…" : c.ok ? c.detail : `${c.detail} · ${t("status.check.fail")}`}
              </strong>
            </li>
          ))}
        </ul>
      </div>
      <Disclaimer />
    </section>
  );
}
