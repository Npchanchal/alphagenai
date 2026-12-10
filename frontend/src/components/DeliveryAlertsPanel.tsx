import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  deleteNotifyPush,
  deleteNotifySubscription,
  fetchNotifications,
  postNotifyCheck,
  postNotifyPush,
  postNotifySubscription,
  putNotifyPreferences,
  type CompanySummary,
  type NotifySnapshot,
} from "../lib/api";
import { useAuth } from "../lib/auth";
import { useEntitlements } from "../lib/entitlements";
import { useI18n } from "../i18n";

const KINDS = [
  ["filing.stored", "ui.DeliveryAlerts.kindFiling"],
  ["gci.published", "ui.DeliveryAlerts.kindGci"],
  ["guidance.accepted", "ui.DeliveryAlerts.kindGuidance"],
  ["commitment.updated", "ui.DeliveryAlerts.kindCommitment"],
] as const;

function urlBase64ToUint8Array(value: string): Uint8Array {
  const padding = "=".repeat((4 - (value.length % 4)) % 4);
  const base64 = (value + padding).replace(/-/g, "+").replace(/_/g, "/");
  const raw = atob(base64);
  const out = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i += 1) out[i] = raw.charCodeAt(i);
  return out;
}

type Props = { companies: CompanySummary[] };
type Cadence = "daily" | "weekly";
type StockPick = { company_id: string; cadence: Cadence };

export default function DeliveryAlertsPanel({ companies }: Props) {
  const { t } = useI18n();
  const { user } = useAuth();
  const { has } = useEntitlements();
  const signedIn = Boolean(user && user.kind !== "guest");
  const desk = signedIn && has("alerts");
  const [snap, setSnap] = useState<NotifySnapshot | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [iosToken, setIosToken] = useState("");
  const [androidToken, setAndroidToken] = useState("");
  const [dropIos, setDropIos] = useState(false);
  const [dropAndroid, setDropAndroid] = useState(false);
  const [picks, setPicks] = useState<StockPick[]>([]);
  const [pickId, setPickId] = useState("");
  const [cadence, setCadence] = useState<Cadence>("daily");
  const [scope, setScope] = useState("company");
  const [companyId, setCompanyId] = useState("");
  const [period, setPeriod] = useState("");
  const [metric, setMetric] = useState("");
  const [commitmentId, setCommitmentId] = useState("");
  const [channels, setChannels] = useState<string[]>(["email"]);
  const [kinds, setKinds] = useState<string[]>(KINDS.map(([id]) => id));
  const [busy, setBusy] = useState(false);

  const load = useCallback(() => {
    if (!signedIn) return;
    fetchNotifications()
      .then((row) => {
        setSnap(row);
        setEmail(row.email || user?.email || "");
        setPhone(row.phone || "");
        setPicks(
          (row.schedules || []).map((rowPick) => ({
            company_id: rowPick.company_id,
            cadence: rowPick.cadence === "weekly" ? "weekly" : "daily",
          })),
        );
        setIosToken("");
        setAndroidToken("");
        setDropIos(false);
        setDropAndroid(false);
      })
      .catch((e: unknown) => setMsg(e instanceof Error ? e.message : t("ui.AccountSettingsPage.saveFailed")));
  }, [signedIn, t, user?.email]);

  useEffect(() => {
    load();
  }, [load]);

  function toggle(list: string[], id: string, set: (next: string[]) => void) {
    set(list.includes(id) ? list.filter((x) => x !== id) : [...list, id]);
  }

  function addPick() {
    const id = pickId || companies[0]?.id;
    if (!id || picks.some((row) => row.company_id === id)) return;
    setPicks([...picks, { company_id: id, cadence }]);
  }

  async function savePreferences() {
    setBusy(true);
    setMsg(null);
    try {
      await putNotifyPreferences({
        email: email.trim() || null,
        phone: phone.trim() || null,
        ios_token: dropIos ? "" : iosToken.trim() || null,
        android_token: dropAndroid ? "" : androidToken.trim() || null,
        stocks: picks,
      });
      setMsg(t("ui.AccountSettingsPage.saved"));
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : t("ui.AccountSettingsPage.saveFailed"));
    } finally {
      setBusy(false);
    }
  }

  async function enablePush() {
    setMsg(null);
    if (!("serviceWorker" in navigator) || !("PushManager" in window) || !snap?.vapid_public_key) {
      setMsg(t("ui.DeliveryAlerts.pushUnavailable"));
      return;
    }
    setBusy(true);
    try {
      const reg = await navigator.serviceWorker.register("/sw.js");
      const permission = await Notification.requestPermission();
      if (permission !== "granted") {
        setMsg(t("ui.DeliveryAlerts.pushDenied"));
        return;
      }
      const sub = await reg.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(snap.vapid_public_key) as BufferSource,
      });
      const json = sub.toJSON();
      await postNotifyPush({
        endpoint: sub.endpoint,
        p256dh: json.keys?.p256dh || "",
        auth: json.keys?.auth || "",
      });
      setMsg(t("ui.AccountSettingsPage.saved"));
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : t("ui.AccountSettingsPage.saveFailed"));
    } finally {
      setBusy(false);
    }
  }

  async function disablePush() {
    if (!("serviceWorker" in navigator)) return;
    setBusy(true);
    setMsg(null);
    try {
      const reg = await navigator.serviceWorker.getRegistration("/sw.js");
      const sub = await reg?.pushManager.getSubscription();
      if (sub) {
        await deleteNotifyPush(sub.endpoint);
        await sub.unsubscribe();
      }
      setMsg(t("ui.AccountSettingsPage.saved"));
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : t("ui.AccountSettingsPage.saveFailed"));
    } finally {
      setBusy(false);
    }
  }

  async function addSub() {
    setBusy(true);
    setMsg(null);
    try {
      await postNotifySubscription({
        scope,
        channels,
        events: kinds,
        company_id: scope === "company" || scope === "item" ? companyId || companies[0]?.id : undefined,
        item_kind: scope === "item" ? (commitmentId ? "commitment" : period ? "guidance" : "gci") : undefined,
        period: period || undefined,
        metric: metric || undefined,
        commitment_id: commitmentId || undefined,
        phone: phone.trim() || undefined,
      });
      setMsg(t("ui.AccountSettingsPage.saved"));
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : t("ui.AccountSettingsPage.saveFailed"));
    } finally {
      setBusy(false);
    }
  }

  async function check() {
    setBusy(true);
    setMsg(null);
    try {
      const res = await postNotifyCheck(channels.length ? channels : ["email"]);
      setMsg(res.record_changed ? t("ui.DeliveryAlerts.checkChanged") : t("ui.DeliveryAlerts.checkOk"));
      load();
    } catch (e) {
      setMsg(e instanceof Error ? e.message : t("ui.AccountSettingsPage.saveFailed"));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel settings-panel" id="delivery" data-testid="delivery-alerts">
      <h2 style={{ marginTop: 0 }}>{t("ui.DeliveryAlerts.title")}</h2>
      <p className="muted" style={{ fontSize: 13 }}>
        {t("ui.DeliveryAlerts.lede")}
      </p>
      {!signedIn ? (
        <p className="muted">
          <Link to="/login" state={{ from: "/account" }}>
            {t("common.login")}
          </Link>
        </p>
      ) : (
        <>
          <p className="muted" style={{ fontSize: 13 }} data-testid="delivery-disclaimer">
            {snap?.disclaimer || t("ui.DeliveryAlerts.disclaimer")}
          </p>
          <div className="auth-form settings-form" data-testid="delivery-preferences">
            <label>
              {t("ui.DeliveryAlerts.email")}
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                data-testid="delivery-email"
                autoComplete="email"
              />
            </label>
            <label>
              {t("ui.DeliveryAlerts.phone")}
              <input
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="+91…"
                data-testid="delivery-phone"
                autoComplete="tel"
              />
            </label>
            <label>
              {t("ui.DeliveryAlerts.ios")}
              <input
                value={iosToken}
                onChange={(e) => {
                  setIosToken(e.target.value);
                  setDropIos(false);
                }}
                data-testid="delivery-ios"
                autoComplete="off"
                spellCheck={false}
              />
            </label>
            {snap?.ios_registered && !dropIos && (
              <p className="muted" style={{ fontSize: 13 }}>
                {t("ui.DeliveryAlerts.iosRegistered", { tail: snap.ios_tail || "" })}{" "}
                <button type="button" className="btn-ghost" onClick={() => setDropIos(true)}>
                  {t("ui.DeliveryAlerts.removeIos")}
                </button>
              </p>
            )}
            <label>
              {t("ui.DeliveryAlerts.android")}
              <input
                value={androidToken}
                onChange={(e) => {
                  setAndroidToken(e.target.value);
                  setDropAndroid(false);
                }}
                data-testid="delivery-android"
                autoComplete="off"
                spellCheck={false}
              />
            </label>
            {snap?.android_registered && !dropAndroid && (
              <p className="muted" style={{ fontSize: 13 }}>
                {t("ui.DeliveryAlerts.androidRegistered", { tail: snap.android_tail || "" })}{" "}
                <button type="button" className="btn-ghost" onClick={() => setDropAndroid(true)}>
                  {t("ui.DeliveryAlerts.removeAndroid")}
                </button>
              </p>
            )}
            <p className="muted" style={{ fontSize: 13 }}>
              {t("ui.DeliveryAlerts.tokenHint")} {t("ui.DeliveryAlerts.phonePushNote")}
            </p>
            <label>
              {t("ui.DeliveryAlerts.stocks")}
              <select
                value={pickId || companies[0]?.id || ""}
                onChange={(e) => setPickId(e.target.value)}
                data-testid="delivery-stock"
              >
                {companies.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.ticker} — {c.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              {t("ui.DeliveryAlerts.cadence")}
              <select value={cadence} onChange={(e) => setCadence(e.target.value === "weekly" ? "weekly" : "daily")} data-testid="delivery-cadence">
                <option value="daily">{t("ui.DeliveryAlerts.daily")}</option>
                <option value="weekly">{t("ui.DeliveryAlerts.weekly")}</option>
              </select>
            </label>
            <button type="button" className="btn" disabled={busy} data-testid="delivery-add-stock" onClick={addPick}>
              {t("ui.DeliveryAlerts.addStock")}
            </button>
            {picks.length === 0 ? (
              <p className="muted">{t("ui.DeliveryAlerts.noStocks")}</p>
            ) : (
              <ul className="alert-list" data-testid="delivery-stocks">
                {picks.map((row) => {
                  const company = companies.find((c) => c.id === row.company_id);
                  return (
                    <li key={row.company_id}>
                      {company ? `${company.ticker} — ${company.name}` : row.company_id}{" "}
                      <select
                        value={row.cadence}
                        aria-label={t("ui.DeliveryAlerts.cadence")}
                        onChange={(e) =>
                          setPicks(
                            picks.map((item) =>
                              item.company_id === row.company_id
                                ? { ...item, cadence: e.target.value === "weekly" ? "weekly" : "daily" }
                                : item,
                            ),
                          )
                        }
                      >
                        <option value="daily">{t("ui.DeliveryAlerts.daily")}</option>
                        <option value="weekly">{t("ui.DeliveryAlerts.weekly")}</option>
                      </select>{" "}
                      <button
                        type="button"
                        className="btn-ghost"
                        onClick={() => setPicks(picks.filter((item) => item.company_id !== row.company_id))}
                      >
                        {t("ui.AccountSettingsPage.remove")}
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
            <button type="button" className="btn-primary" disabled={busy} data-testid="delivery-save-preferences" onClick={() => void savePreferences()}>
              {t("ui.DeliveryAlerts.savePreferences")}
            </button>
          </div>

          {desk ? (
          <div className="auth-form settings-form" style={{ marginTop: 12 }}>
            <div className="row gap">
              <button type="button" className="btn" disabled={busy} data-testid="delivery-push" onClick={() => void enablePush()}>
                {t("ui.DeliveryAlerts.enablePush")}
              </button>
              {(snap?.browsers || 0) > 0 && (
                <button type="button" className="btn-ghost" disabled={busy} onClick={() => void disablePush()}>
                  {t("ui.DeliveryAlerts.disablePush")}
                </button>
              )}
            </div>
            <p className="muted" style={{ fontSize: 13 }}>
              {snap?.push_configured
                ? t("ui.DeliveryAlerts.browsers", { n: snap.browsers })
                : t("ui.DeliveryAlerts.pushServerOff")}
            </p>
          </div>
          ) : (
            <p className="muted" style={{ fontSize: 13 }}>{t("ui.DeliveryAlerts.deskOnly")}</p>
          )}

          {desk && (
          <>
          <div className="auth-form settings-form" style={{ marginTop: 12 }}>
            <label>
              {t("ui.DeliveryAlerts.follow")}
              <select value={scope} onChange={(e) => setScope(e.target.value)} data-testid="delivery-scope">
                <option value="company">{t("ui.DeliveryAlerts.scopeCompany")}</option>
                <option value="watchlist">{t("ui.DeliveryAlerts.scopeWatchlist")}</option>
                <option value="coverage">{t("ui.DeliveryAlerts.scopeCoverage")}</option>
                <option value="item">{t("ui.DeliveryAlerts.scopeItem")}</option>
              </select>
            </label>
            {(scope === "company" || scope === "item") && (
              <label>
                {t("ui.DeliveryAlerts.company")}
                <select
                  value={companyId || companies[0]?.id || ""}
                  onChange={(e) => setCompanyId(e.target.value)}
                  data-testid="delivery-company"
                >
                  {companies.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.ticker} — {c.name}
                    </option>
                  ))}
                </select>
              </label>
            )}
            {scope === "item" && (
              <>
                <label>
                  {t("ui.DeliveryAlerts.period")}
                  <input value={period} onChange={(e) => setPeriod(e.target.value)} data-testid="delivery-period" />
                </label>
                <label>
                  {t("ui.DeliveryAlerts.metric")}
                  <input value={metric} onChange={(e) => setMetric(e.target.value)} data-testid="delivery-metric" />
                </label>
                <label>
                  {t("ui.DeliveryAlerts.commitment")}
                  <input
                    value={commitmentId}
                    onChange={(e) => setCommitmentId(e.target.value)}
                    data-testid="delivery-commitment"
                  />
                </label>
              </>
            )}
            <fieldset>
              <legend>{t("ui.DeliveryAlerts.channels")}</legend>
              {(["email", "sms", "push"] as const).map((id) => (
                <label key={id} style={{ display: "inline-flex", gap: 6, marginRight: 12 }}>
                  <input
                    type="checkbox"
                    checked={channels.includes(id)}
                    onChange={() => toggle(channels, id, setChannels)}
                  />
                  {t(`ui.DeliveryAlerts.channel.${id}`)}
                </label>
              ))}
            </fieldset>
            <fieldset>
              <legend>{t("ui.DeliveryAlerts.kinds")}</legend>
              {KINDS.map(([id, key]) => (
                <label key={id} style={{ display: "block" }}>
                  <input type="checkbox" checked={kinds.includes(id)} onChange={() => toggle(kinds, id, setKinds)} />{" "}
                  {t(key)}
                </label>
              ))}
            </fieldset>
            <div className="row gap">
              <button type="button" className="btn-primary" disabled={busy} data-testid="delivery-save" onClick={() => void addSub()}>
                {t("ui.DeliveryAlerts.saveFollow")}
              </button>
              <button type="button" className="btn-ghost" disabled={busy} data-testid="delivery-check" onClick={() => void check()}>
                {t("ui.DeliveryAlerts.check")}
              </button>
            </div>
          </div>

          {(snap?.subscriptions.length || 0) > 0 && (
            <ul className="alert-list" data-testid="delivery-subscriptions">
              {snap!.subscriptions.map((s) => (
                <li key={s.subscription_id}>
                  {s.scope}
                  {s.company_id ? ` · ${s.company_id}` : ""} {s.channels.join(", ")}{" "}
                  <button
                    type="button"
                    className="btn-ghost"
                    onClick={() => {
                      void deleteNotifySubscription(s.subscription_id).then(load);
                    }}
                  >
                    {t("ui.AccountSettingsPage.remove")}
                  </button>
                </li>
              ))}
            </ul>
          )}
          </>
          )}

          <h3>{t("ui.DeliveryAlerts.recent")}</h3>
          {(snap?.deliveries.length || 0) === 0 ? (
            <p className="muted">{t("ui.DeliveryAlerts.none")}</p>
          ) : (
            <ul className="alert-list" data-testid="delivery-log">
              {snap!.deliveries.map((d) => (
                <li key={d.id}>
                  <span className="mono">{d.status}</span> · {d.channel} · {d.subject}
                </li>
              ))}
            </ul>
          )}
        </>
      )}
      {msg && (
        <p className="muted" data-testid="delivery-msg">
          {msg}
        </p>
      )}
    </div>
  );
}
