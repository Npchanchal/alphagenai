import type { GciMethod, GciMethodCode } from "../lib/api";
import { METHOD_STATUS_LABEL, methodTooltip } from "../lib/gciMethod";

type Props = {
  methods: GciMethod[];
  selectedCode?: GciMethodCode | string | null;
  /** Start open on Workbench; closed by default on dense chrome. */
  defaultOpen?: boolean;
  className?: string;
};

/** Customer-facing reference for all six named GCI methods. */
export default function GciMethodGuide({
  methods,
  selectedCode,
  defaultOpen = false,
  className = "",
}: Props) {
  if (!methods.length) return null;

  return (
    <details
      className={`gci-method-guide ${className}`.trim()}
      data-testid="gci-method-guide"
      open={defaultOpen || undefined}
    >
      <summary>What each GCI method means</summary>
      <p className="muted gci-method-guide__lede">
        Preview switches the number on your seat only. The published method stays on dossiers, the
        Screener and the Snapshot until a methodology change is ledged and logged.
      </p>
      <dl className="gci-method-guide__list">
        {methods.map((m) => {
          const active = m.code === selectedCode;
          return (
            <div
              key={m.code}
              className={active ? "gci-method-guide__row is-selected" : "gci-method-guide__row"}
              data-testid={`gci-method-guide-${m.code}`}
              title={methodTooltip(m)}
            >
              <dt>
                <span className="gci-method-guide__name">{m.label}</span>
                <span className="gci-method-guide__status">{METHOD_STATUS_LABEL[m.status]}</span>
                {m.status === "published" ? (
                  <span className="gci-method-guide__badge">Published index</span>
                ) : null}
              </dt>
              <dd>
                {m.when_to_use ? (
                  <p className="gci-method-guide__when">
                    <strong>When to use.</strong> {m.when_to_use}
                  </p>
                ) : null}
                <p>{m.summary}</p>
              </dd>
            </div>
          );
        })}
      </dl>
    </details>
  );
}
