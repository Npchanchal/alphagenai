import { describe, expect, it } from "vitest";
import {
  FINOPS_SITE,
  finopsAbsoluteUrl,
  finopsCanonicalPath,
  finopsTo,
  isFinopsHost,
} from "./finops";

describe("finops host helpers", () => {
  it("detects the product host", () => {
    expect(isFinopsHost("finops.citealpha.com")).toBe(true);
    expect(isFinopsHost("finops.localhost")).toBe(true);
    expect(isFinopsHost("citealpha.com")).toBe(false);
    expect(isFinopsHost("www.citealpha.com")).toBe(false);
  });

  it("maps apex and host paths to the same canonical short path", () => {
    expect(finopsCanonicalPath("/finops", false)).toBe("/");
    expect(finopsCanonicalPath("/finops/modules", false)).toBe("/modules");
    expect(finopsCanonicalPath("/modules", true)).toBe("/modules");
    expect(finopsCanonicalPath("/", true)).toBe("/");
  });

  it("builds in-app links for both hosts", () => {
    expect(finopsTo("/", false)).toBe("/finops");
    expect(finopsTo("/pilot", false)).toBe("/finops/pilot");
    expect(finopsTo("/app", false)).toBe("/finops/app");
    expect(finopsTo("/", true)).toBe("/");
    expect(finopsTo("/trust", true)).toBe("/trust");
    expect(finopsTo("/gst", true)).toBe("/gst");
  });

  it("keeps absolute URLs on the FinOps host", () => {
    expect(finopsAbsoluteUrl("/")).toBe(`${FINOPS_SITE}/`);
    expect(finopsAbsoluteUrl("/modules")).toBe(`${FINOPS_SITE}/modules`);
  });
});
