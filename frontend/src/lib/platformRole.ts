/** Platform super is these operator logins. The server refuses the role for every other email. */
export const PLATFORM_SUPER_EMAILS = new Set([
  "dk@citealpha.com",
  "admin.team@citealpha.com",
]);

type RoleUser = {
  kind?: string | null;
  account_type?: string | null;
  org_id?: string | null;
  role?: string | null;
  email?: string | null;
  platform_admin_role?: string | null;
} | null | undefined;

export function isPlatformSuper(user: RoleUser): boolean {
  if (!user || user.platform_admin_role !== "super") return false;
  return PLATFORM_SUPER_EMAILS.has((user.email || "").trim().toLowerCase());
}

/** Organisation owner/admin (B2B seat) — same bar as AdminMenuBar / OrgRoutes. */
export function isOrgAdmin(user: RoleUser): boolean {
  return (
    !!user &&
    user.kind !== "guest" &&
    user.account_type !== "retail" &&
    !!user.org_id &&
    (user.role === "owner" || user.role === "admin")
  );
}

/** Any platform admin seat, including super. */
export function isPlatformAdmin(user: RoleUser): boolean {
  return !!(user?.platform_admin_role || "").trim();
}

/** Method compare + feedback: org admins and platform admin/super seats only. */
export function canSeeMethodsCompare(user: RoleUser): boolean {
  return isOrgAdmin(user) || isPlatformAdmin(user);
}
