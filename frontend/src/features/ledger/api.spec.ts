import { describe, expect, it } from "vitest";

import { resolveApiBase } from "./api";

describe("resolveApiBase", () => {
  it("uses same origin when the env is empty or missing", () => {
    expect(resolveApiBase(undefined)).toBe("");
    expect(resolveApiBase("")).toBe("");
    expect(resolveApiBase("   ")).toBe("");
    expect(resolveApiBase("")).not.toContain("127.0.0.1");
  });

  it("keeps an explicit API origin for local Vite", () => {
    expect(resolveApiBase("http://127.0.0.1:8000")).toBe("http://127.0.0.1:8000");
  });
});
