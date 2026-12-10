/** CiteAlpha FinOps — sister product under Ocotillo Innovation Private Limited. */

export const FINOPS_PRODUCT_NAME = "CiteAlpha FinOps";
export const FINOPS_TAGLINE = "Cash, collections, GST, and approvals — on top of the books you already run.";
export const FINOPS_HOST_PREFIX = "finops.";
export const FINOPS_PUBLIC_HOST = "finops.citealpha.com";
export const FINOPS_SITE = `https://${FINOPS_PUBLIC_HOST}`;
export const FINOPS_CONTACT_EMAIL = "sales@citealpha.com";

/** True when the browser is on the FinOps product host (or local override). */
export function isFinopsHost(hostname = typeof window !== "undefined" ? window.location.hostname : ""): boolean {
  const host = hostname.toLowerCase();
  if (host === FINOPS_PUBLIC_HOST || host.startsWith(FINOPS_HOST_PREFIX)) return true;
  if (host === "finops.localhost" || host === "finops.127.0.0.1") return true;
  return false;
}

/**
 * Map apex `/finops…` paths and FinOps-host short paths to a canonical FinOps path
 * used for SEO (`/`, `/modules`, `/trust`, `/pilot`).
 */
export function finopsCanonicalPath(pathname: string, onFinopsHost = isFinopsHost()): string {
  const raw = pathname.length > 1 && pathname.endsWith("/") ? pathname.replace(/\/+$/, "") : pathname;
  if (onFinopsHost) {
    if (raw === "/" || raw === "") return "/";
    return raw;
  }
  if (raw === "/finops") return "/";
  if (raw.startsWith("/finops/")) return raw.slice("/finops".length) || "/";
  return raw;
}

export type FinOpsShortPath =
  | "/"
  | "/modules"
  | "/trust"
  | "/pilot"
  | "/app"
  | "/connectors"
  | "/approvals"
  | "/payouts"
  | "/gst"
  | "/lender";

/** In-app Link `to` for a FinOps page, correct on both hosts. */
export function finopsTo(shortPath: FinOpsShortPath, onFinopsHost = isFinopsHost()): string {
  if (onFinopsHost) return shortPath;
  if (shortPath === "/") return "/finops";
  return `/finops${shortPath}`;
}

/** Absolute public URL for a FinOps page (always the product host). */
export function finopsAbsoluteUrl(shortPath: string): string {
  const p = shortPath === "/" ? "/" : shortPath.startsWith("/") ? shortPath : `/${shortPath}`;
  return p === "/" ? `${FINOPS_SITE}/` : `${FINOPS_SITE}${p}`;
}

export function finopsCopyrightLine(year = new Date().getFullYear()): string {
  return `© ${year} Ocotillo Innovation Private Limited. All rights reserved. ${FINOPS_PRODUCT_NAME} is a product of Ocotillo Innovation Private Limited.`;
}

export const FINOPS_MODULES = [
  {
    id: "cash",
    titleKey: "finops.mod.cash.title",
    textKey: "finops.mod.cash.text",
  },
  {
    id: "collections",
    titleKey: "finops.mod.collections.title",
    textKey: "finops.mod.collections.text",
  },
  {
    id: "payables",
    titleKey: "finops.mod.payables.title",
    textKey: "finops.mod.payables.text",
  },
  {
    id: "recon",
    titleKey: "finops.mod.recon.title",
    textKey: "finops.mod.recon.text",
  },
  {
    id: "gst",
    titleKey: "finops.mod.gst.title",
    textKey: "finops.mod.gst.text",
  },
  {
    id: "close",
    titleKey: "finops.mod.close.title",
    textKey: "finops.mod.close.text",
  },
  {
    id: "approvals",
    titleKey: "finops.mod.approvals.title",
    textKey: "finops.mod.approvals.text",
  },
  {
    id: "rbac",
    titleKey: "finops.mod.rbac.title",
    textKey: "finops.mod.rbac.text",
  },
] as const;
