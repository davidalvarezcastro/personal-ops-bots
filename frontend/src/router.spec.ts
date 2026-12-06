import { describe, expect, it } from "vitest";

import { router } from "./router";

describe("router", () => {
  it("has no login route", () => {
    const names = router.getRoutes().map((route) => route.name);
    const paths = router.getRoutes().map((route) => route.path);
    expect(names).not.toContain("login");
    expect(paths).not.toContain("/login");
  });

  it("has no separate entries list route", () => {
    const names = router.getRoutes().map((route) => route.name);
    const paths = router.getRoutes().map((route) => route.path);
    expect(names).not.toContain("entries");
    expect(paths).not.toContain("/entries");
  });

  it("has a year insights route", () => {
    const paths = router.getRoutes().map((route) => route.path);
    expect(paths).toContain("/year");
  });

  it("has an auto rules route", () => {
    const paths = router.getRoutes().map((route) => route.path);
    expect(paths).toContain("/auto");
  });
});
