import { useEffect, useId, useRef } from "react";
import {
  HUBSPOT_FORMS_SCRIPT,
  HUBSPOT_PORTAL_ID,
  HUBSPOT_REGION,
} from "../lib/hubspotForms";
import { trackEvent } from "../lib/analytics";

type Props = {
  formId: string;
  source: string;
  className?: string;
};

declare global {
  interface Window {
    hbspt?: {
      forms: {
        create: (opts: Record<string, unknown>) => void;
      };
    };
  }
}

let scriptPromise: Promise<void> | null = null;

function loadHubSpotFormsScript(): Promise<void> {
  if (typeof window === "undefined") return Promise.resolve();
  if (window.hbspt?.forms?.create) return Promise.resolve();
  if (scriptPromise) return scriptPromise;
  scriptPromise = new Promise((resolve, reject) => {
    const existing = document.querySelector<HTMLScriptElement>(
      `script[src="${HUBSPOT_FORMS_SCRIPT}"]`,
    );
    if (existing) {
      existing.addEventListener("load", () => resolve());
      existing.addEventListener("error", () => reject(new Error("hubspot_script")));
      if (window.hbspt?.forms?.create) resolve();
      return;
    }
    const el = document.createElement("script");
    el.src = HUBSPOT_FORMS_SCRIPT;
    el.async = true;
    el.charset = "utf-8";
    el.onload = () => resolve();
    el.onerror = () => reject(new Error("hubspot_script"));
    document.body.appendChild(el);
  });
  return scriptPromise;
}

/** Renders a HubSpot form into a target div. Pilot intake stays on PilotRequestForm. */
export default function HubSpotFormEmbed({ formId, source, className }: Props) {
  const reactId = useId();
  const targetId = `hs-form-${formId.slice(0, 8)}-${reactId.replace(/:/g, "")}`;
  const mounted = useRef(false);

  useEffect(() => {
    let cancelled = false;
    mounted.current = true;
    void (async () => {
      try {
        await loadHubSpotFormsScript();
        if (cancelled || !window.hbspt?.forms?.create) return;
        const target = document.getElementById(targetId);
        if (target) target.innerHTML = "";
        window.hbspt.forms.create({
          region: HUBSPOT_REGION,
          portalId: HUBSPOT_PORTAL_ID,
          formId,
          target: `#${targetId}`,
          onFormSubmitted: () => {
            trackEvent("hubspot_form_submit", { source, formId });
          },
        });
      } catch {
        // CSP or network — page still works without the embed.
      }
    })();
    return () => {
      cancelled = true;
      mounted.current = false;
    };
  }, [formId, source, targetId]);

  return (
    <div
      id={targetId}
      className={className ? `hubspot-form-embed ${className}` : "hubspot-form-embed"}
      data-testid={`hubspot-form-${source}`}
      data-hubspot-form={formId}
    />
  );
}
