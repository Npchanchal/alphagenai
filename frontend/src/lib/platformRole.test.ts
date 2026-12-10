import { describe, expect, it } from "vitest";
import { canSeeMethodsCompare, isPlatformSuper } from "./platformRole";

describe("platform super", () => {
  it("opens only for the two operator emails", () => {
    expect(isPlatformSuper({ email: "dk@citealpha.com", platform_admin_role: "super" })).toBe(true);
    expect(
      isPlatformSuper({ email: "Admin.Team@citealpha.com", platform_admin_role: "super" }),
    ).toBe(true);
    expect(isPlatformSuper({ email: "owner.team@citealpha.com", platform_admin_role: "super" })).toBe(
      false,
    );
    expect(isPlatformSuper({ email: "dk@citealpha.com", platform_admin_role: "ops" })).toBe(false);
    expect(isPlatformSuper({ email: "owner@desk.test", platform_admin_role: null })).toBe(false);
    expect(isPlatformSuper(null)).toBe(false);
  });
});

describe("canSeeMethodsCompare", () => {
  it("allows org owner/admin and any platform admin seat", () => {
    expect(
      canSeeMethodsCompare({
        kind: "user",
        account_type: "b2b",
        org_id: "org1",
        role: "admin",
      }),
    ).toBe(true);
    expect(
      canSeeMethodsCompare({
        kind: "user",
        account_type: "b2b",
        org_id: "org1",
        role: "owner",
      }),
    ).toBe(true);
    expect(canSeeMethodsCompare({ platform_admin_role: "ops" })).toBe(true);
    expect(
      canSeeMethodsCompare({ email: "dk@citealpha.com", platform_admin_role: "super" }),
    ).toBe(true);
  });

  it("hides from guests, analysts, and retail", () => {
    expect(canSeeMethodsCompare(null)).toBe(false);
    expect(
      canSeeMethodsCompare({
        kind: "guest",
        account_type: "b2b",
        org_id: "org1",
        role: "admin",
      }),
    ).toBe(false);
    expect(
      canSeeMethodsCompare({
        kind: "user",
        account_type: "b2b",
        org_id: "org1",
        role: "analyst",
      }),
    ).toBe(false);
    expect(
      canSeeMethodsCompare({
        kind: "user",
        account_type: "retail",
        org_id: "org1",
        role: "admin",
      }),
    ).toBe(false);
  });
});
