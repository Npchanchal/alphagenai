import { useCallback, useEffect, useMemo, useState } from "react";
import {
  fetchIndexMethodology,
  type GciMethod,
  type GciMethodCode,
  type GciMethodStatus,
} from "./api";
import { useAuth } from "./auth";
import { useEntitlements } from "./entitlements";

/** Full catalogue — also the customer prefs allowlist. */
export const GCI_METHOD_CODES: GciMethodCode[] = [
  "integrity",
  "classic",
  "delivery",
  "core",
  "range",
  "draft",
];

/** @deprecated Alias — customers configure the full catalogue. */
export const CUSTOMER_GCI_METHOD_CODES = GCI_METHOD_CODES;

export const GCI_METHOD_STORE_KEY = "citealpha.gciMethod";

/** Legacy Workbench picker ids looked like ``classic:v4`` / ``core:v2.4``. */
export const GCI_ALGORITHM_STORE_KEY = "citealpha.gciAlgorithm";

const FALLBACK_METHODS: GciMethod[] = [
  {
    code: "integrity",
    name: "GCI Verity",
    version: "v1",
    algorithm_id: "gci_integrity_v1",
    ruleset: null,
    status: "published",
    summary:
      "The published level: proper range score on the opening guided band (width charge + distance outside).",
    when_to_use: "Public and citable company level — dossiers, Screener, Snapshot.",
    label: "GCI Verity (v1)",
  },
  {
    code: "classic",
    name: "GCI Canon",
    version: "v4",
    algorithm_id: "gci_scoring_v4",
    ruleset: null,
    status: "retired",
    summary: "Retired Canon v4 — Workbench comparison only; not the published level.",
    when_to_use: "Compare against the former published print desks already know.",
    label: "GCI Canon (v4)",
  },
  {
    code: "delivery",
    name: "GCI Outturn",
    version: "v1",
    algorithm_id: "gci_core_delivery_v1",
    ruleset: "delivery",
    status: "alternative",
    summary: "Guidance against the reported result only.",
    when_to_use: "Want accuracy vs the result only — process and commitments stay in companions.",
    label: "GCI Outturn (v1)",
  },
  {
    code: "core",
    name: "GCI Keystone",
    version: "v2.4",
    algorithm_id: "gci_core_v2_4",
    ruleset: "v2.4",
    status: "shadow",
    summary: "Approved v2.4 methodology beside the published level.",
    when_to_use: "Preview the 80% numeric / 20% commitments composite before any promotion.",
    label: "GCI Keystone (v2.4)",
  },
  {
    code: "range",
    name: "GCI Contour",
    version: "v2.4-R2",
    algorithm_id: "gci_core_v2_4_r2",
    ruleset: "v2.4-R2",
    status: "pending_ruling",
    summary: "Range-aware scoring pending methodology ruling.",
    when_to_use: "Stress-test in-range = 100 scoring with a growth floor (awaiting methodology ruling).",
    label: "GCI Contour (v2.4-R2)",
  },
  {
    code: "draft",
    name: "GCI Prospect",
    version: "v2.5",
    algorithm_id: "gci_core_v2_5_proposal",
    ruleset: "v2.5-proposal",
    status: "change_control",
    summary: "Proposed methodology changes for impact analysis.",
    when_to_use: "Impact-analyse proposed methodology changes — never a customer headline.",
    label: "GCI Prospect (v2.5)",
  },
];

export const METHOD_STATUS_LABEL: Record<GciMethodStatus, string> = {
  published: "Published",
  shadow: "Shadow",
  pending_ruling: "Awaiting ruling",
  alternative: "Alternative",
  change_control: "Proposal",
  retired: "Retired",
};

let methodsCache: Promise<GciMethod[]> | null = null;

export function loadGciMethods(): Promise<GciMethod[]> {
  if (!methodsCache) {
    methodsCache = fetchIndexMethodology()
      .then((r) => (r.methods?.length ? r.methods : FALLBACK_METHODS))
      .catch(() => {
        methodsCache = null;
        return FALLBACK_METHODS;
      });
  }
  return methodsCache;
}

export function isGciMethodCode(value: unknown): value is GciMethodCode {
  return typeof value === "string" && (GCI_METHOD_CODES as string[]).includes(value);
}

export function isCustomerGciMethodCode(value: unknown): value is GciMethodCode {
  return isGciMethodCode(value);
}

export function coerceCustomerGciMethod(
  value: unknown,
  published: GciMethodCode = "integrity",
): GciMethodCode {
  if (isGciMethodCode(value)) return value;
  return published;
}

export function methodTooltip(m: Pick<GciMethod, "label" | "summary" | "when_to_use" | "status">): string {
  const status = METHOD_STATUS_LABEL[m.status as GciMethodStatus] ?? m.status;
  const when = m.when_to_use ? ` When to use: ${m.when_to_use}` : "";
  return `${m.label} · ${status}. ${m.summary}${when}`;
}

export function readStoredGciMethod(): GciMethodCode | null {
  try {
    const direct = window.localStorage.getItem(GCI_METHOD_STORE_KEY);
    if (isGciMethodCode(direct)) return direct;
    const legacy = window.localStorage.getItem(GCI_ALGORITHM_STORE_KEY);
    if (!legacy) return null;
    const code = legacy.split(":")[0];
    return isGciMethodCode(code) ? code : null;
  } catch {
    return null;
  }
}

export function writeStoredGciMethod(code: GciMethodCode) {
  if (!isGciMethodCode(code)) return;
  try {
    window.localStorage.setItem(GCI_METHOD_STORE_KEY, code);
  } catch {
    /* private mode */
  }
}

/**
 * Site-wide GCI method preview preference. Desk / labeling / analytics seats
 * may switch among all six named methods; guests stay on the published method.
 * Never promotes a published level.
 */
export function useGciMethodChoice() {
  const { preferences, updatePreferences, user } = useAuth();
  const { has } = useEntitlements();
  const [methods, setMethods] = useState<GciMethod[]>(FALLBACK_METHODS);
  const [ready, setReady] = useState(false);

  const canSelect =
    !!user &&
    user.kind !== "guest" &&
    (has("desk") || has("labeling") || has("analytics_experimental"));

  useEffect(() => {
    let cancelled = false;
    void loadGciMethods().then((rows) => {
      if (cancelled) return;
      setMethods(rows);
      setReady(true);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const publishedCode: GciMethodCode = useMemo(() => {
    const pub = methods.find((m) => m.status === "published");
    return pub && isGciMethodCode(pub.code) ? pub.code : "integrity";
  }, [methods]);

  const method: GciMethodCode = useMemo(() => {
    if (!canSelect) return publishedCode;
    if (isGciMethodCode(preferences?.gci_method)) return preferences!.gci_method!;
    const stored = readStoredGciMethod();
    return stored ?? publishedCode;
  }, [canSelect, preferences?.gci_method, publishedCode]);

  const selected = methods.find((m) => m.code === method) ?? methods[0];
  const isPreview = canSelect && method !== publishedCode;
  const preferred = isGciMethodCode(preferences?.preferred_gci_method)
    ? preferences!.preferred_gci_method
    : null;

  const setMethod = useCallback(
    async (next: GciMethodCode) => {
      if (!isGciMethodCode(next)) return;
      writeStoredGciMethod(next);
      await updatePreferences({ gci_method: next });
    },
    [updatePreferences],
  );

  const preferCurrent = useCallback(async () => {
    if (!isGciMethodCode(method)) return;
    writeStoredGciMethod(method);
    await updatePreferences({ preferred_gci_method: method, gci_method: method });
  }, [method, updatePreferences]);

  return {
    methods,
    allMethods: methods,
    method,
    selected,
    setMethod,
    preferCurrent,
    preferred,
    isPreview,
    canSelect,
    ready,
    publishedCode,
  };
}
