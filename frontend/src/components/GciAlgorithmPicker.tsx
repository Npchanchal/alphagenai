import { useEffect, useState } from "react";
import {
  fetchCompanyGciAlgorithms,
  type GciAlgorithmOption,
  type GciAlgorithmsResponse,
  type GciMethodCode,
  type GciMethodStatus,
} from "../lib/api";
import { isCustomerGciMethodCode, useGciMethodChoice, writeStoredGciMethod } from "../lib/gciMethod";
import { formatScore } from "../lib/score";
import GciMethodGuide from "./GciMethodGuide";

const STATUS_TEXT: Record<GciMethodStatus, string> = {
  published: "Published",
  shadow: "Shadow — not published",
  pending_ruling: "Awaiting methodology ruling",
  alternative: "Alternative view",
  change_control: "Proposal",
  retired: "Retired — comparison only",
};

type Props = {
  companyId: string;
  /** When set, also notify the parent (e.g. Desk Core tab). */
  onSelect?: (option: GciAlgorithmOption) => void;
  className?: string;
  showGuide?: boolean;
};

/** Workbench: all six named methods. Shares the top-bar method preference. */
export default function GciAlgorithmPicker({ companyId, onSelect, className, showGuide = true }: Props) {
  const { method, setMethod, methods: catalogue } = useGciMethodChoice();
  const [data, setData] = useState<GciAlgorithmsResponse | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    if (!companyId) return;
    setErr(null);
    void fetchCompanyGciAlgorithms(companyId)
      .then((body) => {
        setData(body);
        const byMethod =
          body.options.find((o) => o.code === method && (o.is_published || o.code !== "classic")) ||
          body.options.find((o) => o.code === method) ||
          body.options.find((o) => o.is_published) ||
          body.options[0] ||
          null;
        setSelectedId(byMethod?.id ?? null);
        if (byMethod) onSelect?.(byMethod);
      })
      .catch((e: Error) => setErr(e.message));
  }, [companyId, method]); // onSelect is optional notify; omit from deps to avoid re-fetch loops

  const selected = data?.options.find((o) => o.id === selectedId) ?? null;

  const choose = (opt: GciAlgorithmOption) => {
    setSelectedId(opt.id);
    const code = opt.code as GciMethodCode;
    if (isCustomerGciMethodCode(code)) {
      writeStoredGciMethod(code);
      void setMethod(code);
    }
    onSelect?.(opt);
  };

  if (err) {
    return (
      <p className="error" data-testid="gci-algorithm-error">
        {err}
      </p>
    );
  }
  if (!data) {
    return (
      <p className="muted" data-testid="gci-algorithm-loading">
        Loading algorithms…
      </p>
    );
  }

  return (
    <div className={className} data-testid="gci-algorithm-picker">
      <div
        role="group"
        aria-label="GCI algorithm"
        style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 8 }}
      >
        {data.options.map((o) => {
          const tip = [
            o.label,
            STATUS_TEXT[o.status],
            o.when_to_use ? `When to use: ${o.when_to_use}` : null,
            o.summary,
          ]
            .filter(Boolean)
            .join(" · ");
          return (
            <button
              key={o.id}
              type="button"
              className={o.id === selectedId ? "btn-primary" : "btn-ghost"}
              aria-pressed={o.id === selectedId}
              title={tip}
              onClick={() => choose(o)}
              data-testid={`gci-algorithm-${o.id.replace(":", "-")}`}
            >
              {o.name}{" "}
              <span style={{ opacity: 0.75, fontWeight: 400 }}>{o.version}</span>
              {o.is_published ? (
                <span style={{ marginLeft: 6, fontSize: "0.85em", opacity: 0.85 }}>· published</span>
              ) : null}
            </button>
          );
        })}
      </div>
      {selected && (
        <p className="muted" data-testid="gci-algorithm-note">
          <strong>{selected.label}</strong>
          {" · "}
          {STATUS_TEXT[selected.status]}
          {" · level "}
          <strong data-testid="gci-algorithm-level">{formatScore(selected.gci)}</strong>
          {selected.is_published
            ? " (this is the published dossier number)."
            : " (comparison only — does not replace the published level)."}{" "}
          {selected.when_to_use ? (
            <>
              <strong>When to use:</strong> {selected.when_to_use}{" "}
            </>
          ) : null}
          {selected.summary}
        </p>
      )}
      {showGuide ? (
        <GciMethodGuide methods={catalogue} selectedCode={selected?.code ?? method} defaultOpen={false} />
      ) : null}
      <p className="muted" style={{ fontSize: "0.9em" }}>
        {data.note}
      </p>
    </div>
  );
}
