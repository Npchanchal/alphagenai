import { useState } from "react";
import { useI18n } from "../i18n";
import { METHOD_STATUS_LABEL, useGciMethodChoice } from "../lib/gciMethod";

/** Strip under the topbar when a non-Classic method is the session preview. */
export default function GciMethodPreviewBanner() {
  const { t } = useI18n();
  const { isPreview, selected, preferCurrent, preferred, method } = useGciMethodChoice();
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  if (!isPreview || !selected) return null;

  const alreadyPreferred = preferred === method;

  return (
    <div className="gci-method-banner" data-testid="gci-method-preview-banner" role="status">
      <span>
        {t("gciMethod.previewBanner", {
          label: selected.label,
          status: METHOD_STATUS_LABEL[selected.status],
        })}
      </span>
      <button
        type="button"
        className="btn-ghost"
        data-testid="gci-method-prefer"
        disabled={busy || alreadyPreferred}
        onClick={() => {
          setBusy(true);
          void preferCurrent()
            .then(() => setSaved(true))
            .finally(() => setBusy(false));
        }}
      >
        {alreadyPreferred || saved ? t("gciMethod.preferredSaved") : t("gciMethod.preferThis")}
      </button>
    </div>
  );
}
