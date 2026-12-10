/**
 * App routes that are not entries in the primary top nav (NavMenu NAV_ENTRIES).
 * Used by the admin-only Organisation surface map at /org/routes.
 */

export type OffNavRoute = {
  path: string;
  note: string;
  /** When false, path is a pattern / redirect — show as text, not a Link. */
  linkable?: boolean;
};

export type OffNavGroup = {
  id: string;
  title: string;
  lede: string;
  routes: OffNavRoute[];
};

export const OFF_NAV_GROUPS: OffNavGroup[] = [
  {
    id: "product",
    title: "Product pages outside the top nav",
    lede: "Reachable surfaces that sit in the footer or elsewhere, not in Workspace / Learn / Research.",
    routes: [
      {
        path: "/pilot",
        note: "Pilot request form — linked from the footer and Package CTAs.",
      },
    ],
  },
  {
    id: "sights",
    title: "Sights tools (hub only in nav)",
    lede: "Workspace lists /sights. These advanced tools open from the Sights hub.",
    routes: [
      { path: "/sights/themes", note: "Themes" },
      { path: "/sights/street", note: "Street" },
      { path: "/sights/field", note: "Field" },
      { path: "/sights/grid", note: "Grid" },
      { path: "/sights/deep-dive", note: "Deep dive" },
      { path: "/sights/fundamentals", note: "Fundamentals" },
      { path: "/sights/settings", note: "Sights settings" },
    ],
  },
  {
    id: "auth",
    title: "Auth, account, organisation, platform",
    lede: "Signed-in chrome, Organisation menu, Platform bar, or email deep links — not the public top nav.",
    routes: [
      { path: "/login", note: "Sign in" },
      { path: "/register", note: "Create account" },
      { path: "/forgot-password", note: "Password reset request" },
      { path: "/reset-password", note: "Password reset form" },
      { path: "/verify-email", note: "Email verification" },
      { path: "/accept-invite", note: "Organisation invite accept" },
      { path: "/account", note: "Account settings" },
      { path: "/billing", note: "Billing" },
      { path: "/org/settings", note: "Organisation settings" },
      { path: "/org/routes", note: "This map (admin-only)" },
      { path: "/admin", note: "Platform admin portal" },
    ],
  },
  {
    id: "legal",
    title: "Legal",
    lede: "Footer legal links.",
    routes: [
      { path: "/terms", note: "Terms of use" },
      { path: "/privacy", note: "Privacy" },
    ],
  },
  {
    id: "dynamic",
    title: "Dynamic, detail, and redirects",
    lede: "Opened from search, screener, or email — not top-nav destinations.",
    routes: [
      { path: "/", note: "Marketing landing (logo)", linkable: true },
      { path: "/companies/:id", note: "Company dossier", linkable: false },
      { path: "/companies/:id/management", note: "Stock management dossier", linkable: false },
      { path: "/c/:citationId", note: "Citation permalink", linkable: false },
      { path: "/blog/:slug", note: "Blog post", linkable: false },
      { path: "/labeling/:companyId", note: "Labeling company board", linkable: false },
      { path: "/labeling/:companyId/hand", note: "Hand-label workbench", linkable: false },
      { path: "/package", note: "Redirects to /products#plans", linkable: false },
      { path: "/about/tiers", note: "Redirects to /products#features", linkable: false },
      {
        path: "/sights/search|ask|boards|agents|export",
        note: "Retired Sights URLs — redirect to Research or Analyst",
        linkable: false,
      },
      { path: "/404", note: "Not-found page", linkable: false },
    ],
  },
];
