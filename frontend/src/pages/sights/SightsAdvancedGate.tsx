import { useEffect, useState } from "react";
import { Navigate, Outlet } from "react-router-dom";
import { fetchSightsMeta } from "../../lib/api";

/**
 * Advanced Disclosure Explorer routes (themes, street, field, grid, deep-dive,
 * fundamentals, settings). Redirects to the hub when SIGHTS_ADVANCED is off.
 */
export default function SightsAdvancedGate() {
  const [state, setState] = useState<"loading" | "on" | "off">("loading");

  useEffect(() => {
    let cancelled = false;
    void fetchSightsMeta()
      .then((m) => {
        if (!cancelled) setState(m.flags?.SIGHTS_ADVANCED ? "on" : "off");
      })
      .catch(() => {
        if (!cancelled) setState("off");
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (state === "loading") {
    return <p className="muted" data-testid="sights-advanced-loading">…</p>;
  }
  if (state === "off") {
    return <Navigate to="/sights" replace />;
  }
  return <Outlet />;
}
