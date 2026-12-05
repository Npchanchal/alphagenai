import { useI18n } from "../i18n";
import { METHOD_STATUS_LABEL, methodTooltip, useGciMethodChoice } from "../lib/gciMethod";
import type { GciMethodCode } from "../lib/api";
import GciMethodGuide from "./GciMethodGuide";

/** Topbar GCI method picker. Desk preview only — does not promote a published level. */
export default function GciMethodSelect() {
  const { t } = useI18n();
  const { methods, method, setMethod, canSelect, ready, selected } = useGciMethodChoice();

  if (!canSelect || !ready) return null;

  return (
    <div className="gci-method-select-wrap">
      <label
        className="lang-select gci-method-select"
        title={selected ? methodTooltip(selected) : t("gciMethod.selectTitle")}
      >
        <span className="sr-only">{t("gciMethod.selectLabel")}</span>
        <select
          value={method}
          data-testid="global-gci-method-select"
          aria-label={t("gciMethod.selectLabel")}
          onChange={(e) => void setMethod(e.target.value as GciMethodCode)}
        >
          {methods.map((m) => (
            <option key={m.code} value={m.code} title={methodTooltip(m)}>
              {m.name} · {METHOD_STATUS_LABEL[m.status]}
            </option>
          ))}
        </select>
      </label>
    </div>
  );
}

/** Compact method guide for account / desk surfaces that already show the picker. */
export function GciMethodSelectWithGuide() {
  const { methods, method, canSelect, ready } = useGciMethodChoice();
  if (!canSelect || !ready) return null;
  return <GciMethodGuide methods={methods} selectedCode={method} />;
}
