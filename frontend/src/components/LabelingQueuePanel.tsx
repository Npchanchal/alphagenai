import { useCallback, useEffect, useState } from "react";
import {
  fetchLabelingQueue,
  fetchNiftyMilestones,
  patchLabelingQueue,
  postLabelingQueue,
  postNiftyEnqueueLabeling,
  type LabelingQueueItem,
} from "../lib/api";
import { metricDisplayName } from "../lib/score";
import { tipText } from "../lib/glossary";
import { useI18n } from "../i18n";
import InfoTip from "./InfoTip";
import Toast from "./Toast";

type Props = {
  companyId: string;
  companyLabel?: string;
};

/** Priority labeling queue — ops SLA, not HL promotion. Owner: LabelingPage. */
export default function LabelingQueuePanel({ companyId, companyLabel }: Props) {
  const { t } = useI18n();
  const [labelQueue, setLabelQueue] = useState<LabelingQueueItem[]>([]);
  const [labelNiftyOnly, setLabelNiftyOnly] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [niftyMs, setNiftyMs] = useState<{
    milestones: Array<{ id: string; title: string; target: string; status: string }>;
    counts: Record<string, number>;
    nifty_extra_ids?: string[];
    note: string;
    progress: { done: number; total: number };
  } | null>(null);

  const reload = useCallback(async () => {
    const [q, ms] = await Promise.all([
      fetchLabelingQueue().catch(() => ({ items: [] as LabelingQueueItem[] })),
      fetchNiftyMilestones().catch(() => null),
    ]);
    setLabelQueue(q.items || []);
    if (ms) {
      setNiftyMs({
        milestones: ms.milestones,
        counts: ms.counts as Record<string, number>,
        nifty_extra_ids: ms.nifty_extra_ids,
        note: ms.note,
        progress: ms.progress,
      });
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  const visible = (labelQueue || []).filter((item) => {
    if (!labelNiftyOnly) return true;
    const ids = new Set(niftyMs?.nifty_extra_ids || []);
    if (ids.size && item.company_id && ids.has(String(item.company_id))) return true;
    return `${item.note || ""}`.toLowerCase().includes("nifty");
  });

  return (
    <div className="panel desk-panel" data-testid="labeling-queue-panel">
      <Toast message={msg} onDismiss={() => setMsg(null)} />
      <h2 style={{ marginTop: 0 }}>
        {t("ui.DeskPage.labeling.title")} <InfoTip termId="labeling_queue" />
      </h2>
      <p className="muted" style={{ maxWidth: "58ch", lineHeight: 1.5 }} title={tipText("labeling_queue")}>
        {t("ui.DeskPage.labeling.lede")}
      </p>

      <div className="label-queue__toolbar">
        <button
          type="button"
          className="btn-primary"
          onClick={async () => {
            try {
              await postLabelingQueue({
                company_id: companyId,
                priority: "high",
                note: "Labeling desk request",
              });
              await reload();
              setMsg(t("ui.DeskPage.labeling.queuedToast"));
            } catch (e) {
              setMsg((e as Error).message);
            }
          }}
        >
          {t("ui.DeskPage.labeling.queueBtn", {
            company: companyLabel || companyId,
          })}
        </button>
        <label className="label-queue__filter">
          <input
            type="checkbox"
            checked={labelNiftyOnly}
            onChange={(e) => setLabelNiftyOnly(e.target.checked)}
            data-testid="label-nifty-filter"
          />
          <span>{t("ui.DeskPage.labeling.niftyOnly")}</span>
        </label>
      </div>

      {niftyMs && (
        <details className="label-queue__milestones">
          <summary>{t("ui.DeskPage.labeling.milestonesTitle")}</summary>
          <p className="muted" style={{ fontSize: 13 }}>
            {t("ui.DeskPage.labeling.progress", {
              done: niftyMs.progress.done,
              total: niftyMs.progress.total,
              sensex: niftyMs.counts.sensex_hand_labeled ?? "—",
              nifty: niftyMs.counts.nifty_hand_labeled ?? 0,
              queued: niftyMs.counts.nifty_queued ?? 0,
            })}
          </p>
          <ul className="package-steps">
            {niftyMs.milestones.map((m) => (
              <li key={m.id}>
                <strong>{m.title}</strong> · {m.status}
                {m.target ? ` — ${m.target}` : ""}
              </li>
            ))}
          </ul>
          <button
            type="button"
            className="btn"
            style={{ marginTop: 8 }}
            onClick={async () => {
              try {
                const res = await postNiftyEnqueueLabeling();
                setMsg(t("ui.DeskPage.labeling.enqueuedToast", { n: res.enqueued }));
                await reload();
              } catch (e) {
                setMsg((e as Error).message);
              }
            }}
          >
            {t("ui.DeskPage.labeling.enqueueNifty")}
          </button>
          <p className="muted" style={{ fontSize: 12, marginTop: 10 }}>
            {t("ui.DeskPage.labeling.m3m4Note")}
          </p>
        </details>
      )}

      <ul className="label-queue__list">
        {visible.slice(0, 20).map((item) => {
          const kindLabel =
            item.kind === "match_conflict"
              ? t("ui.DeskPage.labeling.conflict")
              : item.kind === "guidance_drop_suggestion"
                ? t("ui.DeskPage.labeling.drop")
                : "";
          const statusNice =
            item.status === "in_progress"
              ? t("ui.DeskPage.labeling.statusInProgress")
              : item.status === "queued"
                ? t("ui.DeskPage.labeling.statusQueued")
                : item.status === "done"
                  ? t("ui.DeskPage.labeling.statusDone")
                  : item.status;
          return (
            <li key={item.id} className="label-queue__item" data-testid={`queue-item-${item.id}`}>
              <div className="label-queue__item-main">
                <div className="label-queue__item-title">
                  <strong>{item.company_name || item.company_id}</strong>
                  <span className="pill">{statusNice}</span>
                  {item.priority === "high" ? (
                    <span className="pill high">{t("ui.DeskPage.labeling.priorityHigh")}</span>
                  ) : null}
                </div>
                <p className="muted label-queue__item-meta">
                  {[item.period, item.metric ? metricDisplayName(item.metric) : "", kindLabel]
                    .filter(Boolean)
                    .join(" · ") || t("ui.DeskPage.labeling.itemGeneric")}
                </p>
                {item.note ? <p className="muted queue-quote">{item.note}</p> : null}
              </div>
              {item.status === "queued" || item.status === "in_progress" ? (
                <div className="label-queue__item-actions">
                  <button
                    type="button"
                    className="btn-primary"
                    data-testid={`queue-done-${item.id}`}
                    onClick={async () => {
                      try {
                        await patchLabelingQueue(item.id, "done");
                        await reload();
                      } catch (e) {
                        setMsg((e as Error).message);
                      }
                    }}
                  >
                    {t("ui.DeskPage.labeling.markDone")}
                  </button>
                  <button
                    type="button"
                    className="btn-ghost"
                    data-testid={`queue-dismiss-${item.id}`}
                    onClick={async () => {
                      try {
                        await patchLabelingQueue(item.id, "cancelled");
                        await reload();
                      } catch (e) {
                        setMsg((e as Error).message);
                      }
                    }}
                  >
                    {t("ui.DeskPage.labeling.dismiss")}
                  </button>
                </div>
              ) : null}
            </li>
          );
        })}
        {!labelQueue?.length && (
          <li className="muted" style={{ padding: "8px 0" }}>
            {t("ui.DeskPage.labeling.empty")}
          </li>
        )}
      </ul>
    </div>
  );
}
