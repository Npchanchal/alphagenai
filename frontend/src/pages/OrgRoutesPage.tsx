import { Link } from "react-router-dom";
import { OFF_NAV_GROUPS } from "../lib/offNavRoutes";
import { useAuth } from "../lib/auth";

/**
 * Admin-only map of App routes that are not primary top-nav entries.
 * Organisation owner/admin or any platform admin seat.
 */
export default function OrgRoutesPage() {
  const { user, loading } = useAuth();

  const orgAdmin =
    !!user &&
    user.kind !== "guest" &&
    user.account_type !== "retail" &&
    !!user.org_id &&
    (user.role === "owner" || user.role === "admin");
  const platformAdmin = !!(user?.platform_admin_role || "").trim();
  const allowed = orgAdmin || platformAdmin;

  if (loading) {
    return (
      <section className="settings-page" data-testid="org-routes-page">
        <p className="muted">Loading…</p>
      </section>
    );
  }

  if (!user || user.kind === "guest") {
    return (
      <section className="settings-page" data-testid="org-routes-page">
        <p className="page-kicker">Organisation</p>
        <h1>Routes outside the top nav</h1>
        <div className="panel settings-panel">
          <p className="muted">Sign in as an organisation or platform admin to open this map.</p>
          <Link to="/login" state={{ from: "/org/routes" }} className="btn-primary">
            Log in
          </Link>
        </div>
      </section>
    );
  }

  if (!allowed) {
    return (
      <section className="settings-page" data-testid="org-routes-page">
        <p className="page-kicker">Organisation</p>
        <h1>Routes outside the top nav</h1>
        <div className="panel settings-panel" data-testid="org-routes-denied">
          <p className="muted">
            This page is for organisation owners, organisation admins, and platform admin seats.
          </p>
          <Link to="/org/settings" className="btn">
            Organisation settings
          </Link>
        </div>
      </section>
    );
  }

  const total = OFF_NAV_GROUPS.reduce((n, g) => n + g.routes.length, 0);

  return (
    <section className="settings-page" data-testid="org-routes-page">
      <p className="page-kicker">Organisation</p>
      <h1>Routes outside the top nav</h1>
      <p className="muted" style={{ maxWidth: "52rem" }}>
        {total} paths that are not primary entries in the public top nav. Grouped for desk and
        platform admins — not a sitemap for guests.
      </p>
      <div className="row gap" style={{ marginBottom: 16, flexWrap: "wrap" }}>
        <Link to="/org/settings" className="btn">
          Organisation settings
        </Link>
        <Link to="/status" className="btn-ghost">
          Service status
        </Link>
      </div>

      {OFF_NAV_GROUPS.map((group) => (
        <div
          key={group.id}
          className="panel settings-panel"
          id={`org-routes-${group.id}`}
          data-testid={`org-routes-${group.id}`}
          style={{ marginBottom: 16 }}
        >
          <h2 style={{ marginTop: 0 }}>
            {group.title}{" "}
            <span className="muted" style={{ fontWeight: 400, fontSize: 14 }}>
              ({group.routes.length})
            </span>
          </h2>
          <p className="muted" style={{ marginTop: 0 }}>
            {group.lede}
          </p>
          <table className="admin-table">
            <thead>
              <tr>
                <th scope="col">Path</th>
                <th scope="col">Note</th>
              </tr>
            </thead>
            <tbody>
              {group.routes.map((row) => (
                <tr key={row.path}>
                  <td>
                    {row.linkable === false ? (
                      <code>{row.path}</code>
                    ) : (
                      <Link to={row.path}>
                        <code>{row.path}</code>
                      </Link>
                    )}
                  </td>
                  <td className="muted">{row.note}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
    </section>
  );
}
