import { useI18n } from "../i18n";
import type { OutcomeView } from "../lib/api";
import { buildRecordParts } from "../lib/score";

type Props = {
  outcomes: OutcomeView[];
  /** Metric ids that produced the published score. The sentence follows these, not a revenue row. */
  metrics?: string[];
  /** Closed periods per metric — picks the primary metric when several scored. */
  periodsByMetric?: Record<string, number>;
  coverageReason?: string | null;
  testId?: string;
};

/** One-sentence delivery record for the dossier header (plan W3.1). */
export default function RecordSentence({
  outcomes,
  metrics,
  periodsByMetric,
  coverageReason,
  testId = "dossier-record",
}: Props) {
  const { t } = useI18n();
  const parts = buildRecordParts(outcomes, metrics, periodsByMetric);
  if (parts.closed === 0) {
    return (
      <p className="dossier-record" data-testid={testId}>
        {coverageReason || t("dossier.record.empty")}
      </p>
    );
  }
  return (
    <p className="dossier-record" data-testid={testId}>
      {t("dossier.record.metric", {
        metric: parts.metricLabel,
        metOrBeat: parts.metOrBeat,
        closed: parts.closed,
        missedClause: parts.missedClause,
      })}
    </p>
  );
}
